from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from datetime import datetime, timedelta
import os
from config import Config
from models import db, Article
from gdrive_service import GoogleDriveService
from wordpress_service import WordPressService

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize services
gdrive = GoogleDriveService(
    credentials_path=app.config['GDRIVE_CREDENTIALS_PATH'],
    token_path=app.config['GDRIVE_TOKEN_PATH'],
    folder_name=app.config['GDRIVE_DRAFTS_FOLDER']
)

wordpress = WordPressService(
    url=app.config['WORDPRESS_URL'],
    username=app.config['WORDPRESS_USERNAME'],
    password=app.config['WORDPRESS_PASSWORD']
)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Main page - list all articles"""
    articles = Article.query.order_by(Article.updated_at.desc()).all()
    return render_template('index.html', articles=articles)

@app.route('/editor')
def editor():
    """Editor page - create new article"""
    return render_template('editor.html', article=None)

@app.route('/editor/<int:article_id>')
def edit_article(article_id):
    """Editor page - edit existing article"""
    article = Article.query.get_or_404(article_id)
    return render_template('editor.html', article=article)

@app.route('/api/articles', methods=['GET'])
def get_articles():
    """Get all articles"""
    status_filter = request.args.get('status')

    query = Article.query
    if status_filter:
        query = query.filter_by(status=status_filter)

    articles = query.order_by(Article.updated_at.desc()).all()
    return jsonify([article.to_dict() for article in articles])

@app.route('/api/articles/<int:article_id>', methods=['GET'])
def get_article(article_id):
    """Get single article"""
    article = Article.query.get_or_404(article_id)
    return jsonify(article.to_dict())

@app.route('/api/articles', methods=['POST'])
def create_article():
    """Create new article"""
    data = request.json

    article = Article(
        title=data.get('title', 'Untitled'),
        content=data.get('content', ''),
        status='draft',
        author=data.get('author'),
        tags=data.get('tags'),
        category=data.get('category')
    )

    db.session.add(article)
    db.session.commit()

    return jsonify({
        'success': True,
        'article': article.to_dict()
    }), 201

@app.route('/api/articles/<int:article_id>', methods=['PUT'])
def update_article(article_id):
    """Update article"""
    article = Article.query.get_or_404(article_id)
    data = request.json

    if 'title' in data:
        article.title = data['title']
    if 'content' in data:
        article.content = data['content']
    if 'author' in data:
        article.author = data['author']
    if 'tags' in data:
        article.tags = data['tags']
    if 'category' in data:
        article.category = data['category']

    article.updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({
        'success': True,
        'article': article.to_dict()
    })

@app.route('/api/articles/<int:article_id>', methods=['DELETE'])
def delete_article(article_id):
    """Delete article"""
    article = Article.query.get_or_404(article_id)

    # Delete from Google Drive if exists
    if article.gdrive_file_id:
        try:
            gdrive.delete_draft(article.gdrive_file_id)
        except Exception as e:
            print(f"Error deleting from Google Drive: {e}")

    db.session.delete(article)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Article deleted'
    })

@app.route('/api/articles/<int:article_id>/save-draft', methods=['POST'])
def save_draft(article_id):
    """Save article draft to Google Drive"""
    article = Article.query.get_or_404(article_id)

    try:
        if article.gdrive_file_id:
            # Update existing draft
            file_id, web_link = gdrive.update_draft(
                article.gdrive_file_id,
                article.title,
                article.content
            )
        else:
            # Create new draft
            file_id, web_link = gdrive.save_draft(
                article.id,
                article.title,
                article.content
            )
            article.gdrive_file_id = file_id

        db.session.commit()

        return jsonify({
            'success': True,
            'gdrive_file_id': file_id,
            'web_link': web_link,
            'message': 'Draft saved to Google Drive'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/articles/<int:article_id>/publish', methods=['POST'])
def publish_article(article_id):
    """Publish article to WordPress"""
    article = Article.query.get_or_404(article_id)
    data = request.json

    status = data.get('status', 'publish')  # publish, draft, future
    scheduled_date = None

    if status == 'future' and data.get('scheduled_for'):
        scheduled_date = datetime.fromisoformat(data['scheduled_for'])
        article.scheduled_for = scheduled_date

    try:
        if article.wordpress_post_id:
            # Update existing post
            result = wordpress.update_post(
                article.wordpress_post_id,
                title=article.title,
                content=article.content,
                status=status,
                tags=article.tags,
                category=article.category
            )
        else:
            # Create new post
            result = wordpress.create_post(
                title=article.title,
                content=article.content,
                status=status,
                tags=article.tags,
                category=article.category,
                scheduled_date=scheduled_date
            )

        if result['success']:
            article.wordpress_post_id = result['post_id']
            article.wordpress_url = result['url']
            article.status = result['status']

            if status == 'publish':
                article.published_at = datetime.utcnow()

            db.session.commit()

            return jsonify({
                'success': True,
                'wordpress_url': result['url'],
                'message': 'Article published to WordPress'
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error')
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/wordpress/test', methods=['GET'])
def test_wordpress():
    """Test WordPress connection"""
    result = wordpress.test_connection()
    return jsonify(result)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get article statistics"""
    total = Article.query.count()
    drafts = Article.query.filter_by(status='draft').count()
    published = Article.query.filter_by(status='published').count()
    scheduled = Article.query.filter_by(status='future').count()

    return jsonify({
        'total': total,
        'drafts': drafts,
        'published': published,
        'scheduled': scheduled
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )

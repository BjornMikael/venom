from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Article(db.Model):
    __tablename__ = 'articles'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    content = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='draft')  # draft, published, scheduled

    # Google Drive
    gdrive_file_id = db.Column(db.String(200))

    # WordPress
    wordpress_post_id = db.Column(db.Integer)
    wordpress_url = db.Column(db.String(500))

    # Metadata
    author = db.Column(db.String(100))
    tags = db.Column(db.String(500))  # Comma separated
    category = db.Column(db.String(100))

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime)
    scheduled_for = db.Column(db.DateTime)

    def __repr__(self):
        return f'<Article {self.id}: {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'status': self.status,
            'gdrive_file_id': self.gdrive_file_id,
            'wordpress_post_id': self.wordpress_post_id,
            'wordpress_url': self.wordpress_url,
            'author': self.author,
            'tags': self.tags,
            'category': self.category,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'scheduled_for': self.scheduled_for.isoformat() if self.scheduled_for else None,
        }

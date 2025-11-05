import requests
from requests.auth import HTTPBasicAuth
import markdown
from datetime import datetime

class WordPressService:
    def __init__(self, url, username, password):
        self.url = url.rstrip('/')
        self.username = username
        self.password = password
        self.api_url = f"{self.url}/wp-json/wp/v2"

    def _get_auth(self):
        """Get HTTP Basic Auth"""
        return HTTPBasicAuth(self.username, self.password)

    def _convert_markdown_to_html(self, md_content):
        """Convert markdown to HTML for WordPress"""
        return markdown.markdown(md_content, extensions=['extra', 'codehilite'])

    def create_post(self, title, content, status='draft', tags=None, category=None, scheduled_date=None):
        """Create a new WordPress post"""
        endpoint = f"{self.api_url}/posts"

        # Convert markdown to HTML
        html_content = self._convert_markdown_to_html(content)

        data = {
            'title': title,
            'content': html_content,
            'status': status,  # draft, publish, future
        }

        # Add tags if provided
        if tags:
            tag_ids = self._get_or_create_tags(tags)
            if tag_ids:
                data['tags'] = tag_ids

        # Add category if provided
        if category:
            cat_id = self._get_or_create_category(category)
            if cat_id:
                data['categories'] = [cat_id]

        # Add scheduled date if provided
        if scheduled_date and status == 'future':
            data['date'] = scheduled_date.isoformat()

        try:
            response = requests.post(
                endpoint,
                json=data,
                auth=self._get_auth(),
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            return {
                'success': True,
                'post_id': result['id'],
                'url': result['link'],
                'status': result['status']
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }

    def update_post(self, post_id, title=None, content=None, status=None, tags=None, category=None):
        """Update an existing WordPress post"""
        endpoint = f"{self.api_url}/posts/{post_id}"

        data = {}

        if title:
            data['title'] = title

        if content:
            data['content'] = self._convert_markdown_to_html(content)

        if status:
            data['status'] = status

        if tags:
            tag_ids = self._get_or_create_tags(tags)
            if tag_ids:
                data['tags'] = tag_ids

        if category:
            cat_id = self._get_or_create_category(category)
            if cat_id:
                data['categories'] = [cat_id]

        try:
            response = requests.post(
                endpoint,
                json=data,
                auth=self._get_auth(),
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            return {
                'success': True,
                'post_id': result['id'],
                'url': result['link'],
                'status': result['status']
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }

    def delete_post(self, post_id):
        """Delete a WordPress post"""
        endpoint = f"{self.api_url}/posts/{post_id}"

        try:
            response = requests.delete(
                endpoint,
                auth=self._get_auth(),
                timeout=30
            )
            response.raise_for_status()

            return {
                'success': True,
                'message': 'Post deleted successfully'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _get_or_create_tags(self, tags_string):
        """Get or create tags from comma-separated string"""
        if not tags_string:
            return []

        tags = [tag.strip() for tag in tags_string.split(',')]
        tag_ids = []

        for tag_name in tags:
            # Search for existing tag
            response = requests.get(
                f"{self.api_url}/tags",
                params={'search': tag_name},
                auth=self._get_auth()
            )

            if response.status_code == 200:
                existing_tags = response.json()
                if existing_tags:
                    tag_ids.append(existing_tags[0]['id'])
                else:
                    # Create new tag
                    create_response = requests.post(
                        f"{self.api_url}/tags",
                        json={'name': tag_name},
                        auth=self._get_auth()
                    )
                    if create_response.status_code == 201:
                        tag_ids.append(create_response.json()['id'])

        return tag_ids

    def _get_or_create_category(self, category_name):
        """Get or create a category"""
        if not category_name:
            return None

        # Search for existing category
        response = requests.get(
            f"{self.api_url}/categories",
            params={'search': category_name},
            auth=self._get_auth()
        )

        if response.status_code == 200:
            existing_cats = response.json()
            if existing_cats:
                return existing_cats[0]['id']
            else:
                # Create new category
                create_response = requests.post(
                    f"{self.api_url}/categories",
                    json={'name': category_name},
                    auth=self._get_auth()
                )
                if create_response.status_code == 201:
                    return create_response.json()['id']

        return None

    def test_connection(self):
        """Test WordPress connection"""
        try:
            response = requests.get(
                f"{self.api_url}/posts",
                params={'per_page': 1},
                auth=self._get_auth(),
                timeout=10
            )
            response.raise_for_status()
            return {
                'success': True,
                'message': 'WordPress connection successful'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e)
            }

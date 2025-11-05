import os
import pickle
import io
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload
from google.auth.transport.requests import Request
from datetime import datetime

class GoogleDriveService:
    def __init__(self, credentials_path, token_path, folder_name='Riepu Drafts'):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.folder_name = folder_name
        self.service = None
        self.folder_id = None

    def authenticate(self):
        """Authenticate with Google Drive using existing token.pickle"""
        creds = None

        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)

        # If credentials are invalid or expired, refresh them
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)

        if not creds or not creds.valid:
            raise Exception("No valid credentials found. Please run OAuth flow first.")

        self.service = build('drive', 'v3', credentials=creds)
        return True

    def get_or_create_folder(self):
        """Get or create the Riepu Drafts folder"""
        if not self.service:
            self.authenticate()

        # Search for existing folder
        query = f"name='{self.folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = self.service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
        items = results.get('files', [])

        if items:
            self.folder_id = items[0]['id']
            return self.folder_id

        # Create folder if it doesn't exist
        file_metadata = {
            'name': self.folder_name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        folder = self.service.files().create(body=file_metadata, fields='id').execute()
        self.folder_id = folder.get('id')
        return self.folder_id

    def save_draft(self, article_id, title, content):
        """Save or update a draft on Google Drive"""
        if not self.service:
            self.authenticate()

        if not self.folder_id:
            self.get_or_create_folder()

        # Create markdown content
        markdown_content = f"# {title}\n\n{content}"
        file_data = io.BytesIO(markdown_content.encode('utf-8'))

        filename = f"article_{article_id}_{title[:50].replace('/', '-')}.md"

        media = MediaIoBaseUpload(file_data, mimetype='text/markdown', resumable=True)

        file_metadata = {
            'name': filename,
            'parents': [self.folder_id]
        }

        # Create new file
        file = self.service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, webViewLink'
        ).execute()

        return file.get('id'), file.get('webViewLink')

    def update_draft(self, file_id, title, content):
        """Update an existing draft on Google Drive"""
        if not self.service:
            self.authenticate()

        # Create markdown content
        markdown_content = f"# {title}\n\n{content}"
        file_data = io.BytesIO(markdown_content.encode('utf-8'))

        media = MediaIoBaseUpload(file_data, mimetype='text/markdown', resumable=True)

        # Update existing file
        file = self.service.files().update(
            fileId=file_id,
            media_body=media,
            fields='id, webViewLink'
        ).execute()

        return file.get('id'), file.get('webViewLink')

    def delete_draft(self, file_id):
        """Delete a draft from Google Drive"""
        if not self.service:
            self.authenticate()

        self.service.files().delete(fileId=file_id).execute()
        return True

    def list_drafts(self):
        """List all drafts in the Riepu Drafts folder"""
        if not self.service:
            self.authenticate()

        if not self.folder_id:
            self.get_or_create_folder()

        query = f"'{self.folder_id}' in parents and trashed=false"
        results = self.service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name, createdTime, modifiedTime, webViewLink)',
            orderBy='modifiedTime desc'
        ).execute()

        return results.get('files', [])

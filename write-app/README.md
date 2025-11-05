# 📝 write.riepu.fi - Article Management System

A comprehensive writing and article management system for Riepu.fi. Write articles in Markdown, save drafts to Google Drive, and publish directly to WordPress.

## ✨ Features

- **Markdown Editor**: Beautiful, easy-to-use markdown editor with live preview
- **Google Drive Integration**: Auto-save drafts to Google Drive for backup
- **WordPress Publishing**: Direct publishing to WordPress (riepu.fi)
- **Article Management**: Track article status (draft, published, scheduled)
- **Scheduled Publishing**: Schedule articles for future publication
- **Tags & Categories**: Organize articles with tags and categories
- **Auto-save**: Automatic saving every 2 minutes

## 🛠️ Tech Stack

- **Backend**: Flask + SQLAlchemy
- **Database**: PostgreSQL (shared with riepu_reviews)
- **Frontend**: Vanilla JavaScript + EasyMDE (Markdown Editor)
- **Storage**: Google Drive API
- **Publishing**: WordPress REST API
- **Hosting**: Cloudflare Tunnel

## 📋 Prerequisites

- VPS server (Ubuntu 24.04)
- Python 3.12+
- PostgreSQL database
- Google Drive API credentials (already set up)
- WordPress site with REST API enabled
- Cloudflare Tunnel configured

## 🚀 Deployment Instructions

### 1. Upload Files to Server

```bash
# On your local machine
cd write-app
scp -r * root@172.245.118.28:/root/riepu-complete-system/write-app/
```

### 2. SSH to Your Server

```bash
ssh root@172.245.118.28
cd /root/riepu-complete-system/write-app
```

### 3. Run Deployment Script

```bash
chmod +x deploy.sh
./deploy.sh
```

The script will:
- Create virtual environment
- Install dependencies
- Create database tables
- Install systemd service
- Start the application

### 4. Configure WordPress Credentials

Edit the systemd service file:

```bash
nano /etc/systemd/system/riepu-write.service
```

Update these lines:
```
Environment="WORDPRESS_USERNAME=your-wordpress-username"
Environment="WORDPRESS_PASSWORD=your-wordpress-app-password"
Environment="SECRET_KEY=generate-a-random-secret-key"
```

To generate a WordPress App Password:
1. Log in to WordPress admin
2. Go to Users → Profile
3. Scroll to "Application Passwords"
4. Create new app password for "Riepu Writer"
5. Copy the password and paste it in the service file

Then reload:
```bash
sudo systemctl daemon-reload
sudo systemctl restart riepu-write
```

### 5. Update Cloudflare Tunnel

Edit your Cloudflare tunnel config:

```bash
nano /etc/cloudflared/config.yml
```

Add this entry to the ingress section:

```yaml
ingress:
  - hostname: write.riepu.fi
    service: http://localhost:8003
  # ... rest of your config
```

Restart cloudflared:

```bash
sudo systemctl restart cloudflared
```

### 6. Verify Installation

Check service status:
```bash
sudo systemctl status riepu-write
```

View logs:
```bash
journalctl -u riepu-write -f
```

Test the application:
```bash
curl http://localhost:8003
```

Visit: https://write.riepu.fi

## 📊 Database Schema

The application creates an `articles` table with the following columns:

- `id`: Primary key
- `title`: Article title
- `content`: Article content (Markdown)
- `status`: draft, published, future
- `gdrive_file_id`: Google Drive file ID
- `wordpress_post_id`: WordPress post ID
- `wordpress_url`: Published article URL
- `author`: Author name
- `tags`: Comma-separated tags
- `category`: Article category
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `published_at`: Publication timestamp
- `scheduled_for`: Scheduled publication time

## 🎯 Usage

### Creating a New Article

1. Visit https://write.riepu.fi
2. Click "New Article"
3. Write your content in Markdown
4. Fill in metadata (title, author, category, tags)
5. Click "Save" to save locally
6. Click "Save to Drive" to backup to Google Drive
7. Click "Publish" to publish to WordPress

### Publishing Options

- **Publish Immediately**: Article goes live on WordPress right away
- **Save as Draft**: Article is saved as draft on WordPress
- **Schedule for Later**: Set a future date/time for publication

### Managing Articles

- View all articles on the main page
- Filter by status: All, Drafts, Published, Scheduled
- Edit existing articles by clicking on them
- Delete articles with the Delete button

## 🔧 API Endpoints

### Articles
- `GET /api/articles` - List all articles
- `GET /api/articles/<id>` - Get single article
- `POST /api/articles` - Create new article
- `PUT /api/articles/<id>` - Update article
- `DELETE /api/articles/<id>` - Delete article

### Actions
- `POST /api/articles/<id>/save-draft` - Save to Google Drive
- `POST /api/articles/<id>/publish` - Publish to WordPress

### Utilities
- `GET /api/stats` - Get article statistics
- `GET /api/wordpress/test` - Test WordPress connection

## 📁 Project Structure

```
write-app/
├── app.py                  # Main Flask application
├── config.py              # Configuration
├── models.py              # Database models
├── gdrive_service.py      # Google Drive integration
├── wordpress_service.py   # WordPress integration
├── requirements.txt       # Python dependencies
├── deploy.sh             # Deployment script
├── riepu-write.service   # Systemd service file
├── templates/
│   ├── base.html         # Base template
│   ├── index.html        # Article list page
│   └── editor.html       # Editor page
└── static/
    ├── css/
    │   └── style.css     # Styles
    └── js/
        ├── index.js      # Article list JS
        └── editor.js     # Editor JS
```

## 🐛 Troubleshooting

### Service won't start

Check logs:
```bash
journalctl -u riepu-write -n 50
```

Check detailed error logs:
```bash
tail -f /var/log/riepu-write-error.log
```

### Database connection errors

Verify PostgreSQL is running:
```bash
sudo systemctl status postgresql
```

Test database connection:
```bash
psql -U riepu -d riepu_reviews -c "SELECT 1;"
```

### Google Drive errors

Verify credentials exist:
```bash
ls -la /root/riepu-complete-system/review-bot/token.pickle
ls -la /root/riepu-complete-system/review-bot/credentials.json
```

### WordPress publishing fails

Test WordPress connection:
```bash
curl https://write.riepu.fi/api/wordpress/test
```

Verify WordPress credentials are correct in:
```bash
/etc/systemd/system/riepu-write.service
```

### Can't access write.riepu.fi

Check Cloudflare tunnel:
```bash
sudo systemctl status cloudflared
```

Verify tunnel config:
```bash
cat /etc/cloudflared/config.yml
```

## 🔄 Maintenance

### Restarting the Service

```bash
sudo systemctl restart riepu-write
```

### Updating the Application

```bash
cd /root/riepu-complete-system/write-app
source venv/bin/activate
git pull  # if using git
pip install -r requirements.txt --upgrade
sudo systemctl restart riepu-write
```

### Backup Database

```bash
pg_dump -U riepu riepu_reviews -t articles > articles_backup.sql
```

### View Logs

```bash
# Live logs
journalctl -u riepu-write -f

# Last 100 lines
journalctl -u riepu-write -n 100

# Logs from today
journalctl -u riepu-write --since today
```

## 🎨 Customization

### Change Port

Edit `/etc/systemd/system/riepu-write.service`:
```
Environment="PORT=8003"  # Change to your desired port
```

Update Cloudflare tunnel config accordingly.

### Customize Editor

The markdown editor (EasyMDE) can be customized in `static/js/editor.js`.

### Add Custom Styles

Edit `static/css/style.css` to customize the appearance.

## 📝 Notes

- All drafts are automatically saved to Google Drive in the "Riepu Drafts" folder
- WordPress posts are created using the WordPress REST API
- The application uses the same PostgreSQL database as the review bot
- Auto-save runs every 2 minutes for existing articles
- Markdown is converted to HTML before publishing to WordPress

## 🔗 Related Services

- Review Bot: Port 8001
- Admin Dashboard: admin.riepu.fi (Port 8002)
- Write Service: write.riepu.fi (Port 8003)
- Covers CDN: covers.riepu.fi (Cloudflare Worker)
- Photos CDN: photos.riepu.fi (Cloudflare Worker)

## 📧 Support

For issues or questions, check the logs first:
```bash
journalctl -u riepu-write -f
```

## 📄 License

Part of the Riepu.fi ecosystem.

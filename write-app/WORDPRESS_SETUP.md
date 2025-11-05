# WordPress Setup Guide for write.riepu.fi

This guide explains how to set up WordPress to work with the write.riepu.fi article management system.

## Prerequisites

- WordPress site running at riepu.fi
- Admin access to WordPress
- WordPress REST API enabled (enabled by default in WordPress 4.7+)

## Step 1: Enable WordPress REST API

The WordPress REST API should be enabled by default. To verify:

1. Visit: `https://riepu.fi/wp-json/wp/v2/posts`
2. You should see JSON data (even if empty)
3. If you see an error, the REST API might be disabled by a plugin

## Step 2: Create Application Password

WordPress Application Passwords allow apps to authenticate without your main password.

1. Log in to WordPress admin panel (`https://riepu.fi/wp-admin`)
2. Go to **Users → Profile** (or **Users → Your Profile**)
3. Scroll down to **Application Passwords** section
4. In the "New Application Password Name" field, type: `Riepu Writer`
5. Click **Add New Application Password**
6. WordPress will generate a password like: `xxxx xxxx xxxx xxxx xxxx xxxx`
7. **IMPORTANT**: Copy this password immediately! You won't see it again.
8. Remove the spaces from the password (it should be one continuous string)

Example:
- Generated: `abcd efgh ijkl mnop qrst uvwx`
- Use: `abcdefghijklmnopqrstuvwx`

## Step 3: Update Service Configuration

SSH to your server and edit the systemd service file:

```bash
ssh root@172.245.118.28
sudo nano /etc/systemd/system/riepu-write.service
```

Update these environment variables:

```
Environment="WORDPRESS_URL=https://riepu.fi"
Environment="WORDPRESS_USERNAME=your-admin-username"
Environment="WORDPRESS_PASSWORD=abcdefghijklmnopqrstuvwx"
```

Replace:
- `your-admin-username` with your WordPress admin username
- `abcdefghijklmnopqrstuvwx` with the application password you generated

## Step 4: Reload and Restart Service

```bash
sudo systemctl daemon-reload
sudo systemctl restart riepu-write
```

## Step 5: Test WordPress Connection

Visit the API test endpoint:

```bash
curl https://write.riepu.fi/api/wordpress/test
```

You should see:
```json
{
  "success": true,
  "message": "WordPress connection successful"
}
```

Or visit in browser:
- https://write.riepu.fi/api/wordpress/test

## Troubleshooting

### Error: "401 Unauthorized"

**Cause**: Wrong username or password

**Solution**:
1. Verify your WordPress username is correct
2. Generate a new application password
3. Make sure you removed all spaces from the password
4. Update the service file and restart

### Error: "REST API not found"

**Cause**: WordPress REST API is disabled

**Solution**:
1. Check if a security plugin is blocking the REST API
2. Common culprils: Wordfence, iThemes Security, All In One WP Security
3. In the plugin settings, whitelist the REST API or add your VPS IP to allowlist

### Error: "Connection timeout"

**Cause**: Network issues or wrong URL

**Solution**:
1. Verify WordPress URL is correct: `https://riepu.fi`
2. Test connection manually: `curl https://riepu.fi/wp-json/wp/v2/posts`
3. Check firewall rules on WordPress server

### Application Passwords section not visible

**Cause**: Using older WordPress version or HTTPS not enabled

**Solution**:
1. Update WordPress to latest version (5.6+)
2. Ensure your site uses HTTPS (required for Application Passwords)
3. If still not visible, add this to `wp-config.php`:
   ```php
   define('APPLICATION_PASSWORD_AUTH', true);
   ```

## Testing the Integration

### Test 1: Create Draft

1. Go to https://write.riepu.fi
2. Click "New Article"
3. Write some test content
4. Click "Save"
5. Click "Publish" → Select "Save as draft on WordPress"
6. Click "Publish"
7. Go to WordPress admin → Posts
8. You should see your article as a draft

### Test 2: Publish Article

1. Create or edit an article
2. Click "Publish" → Select "Publish immediately"
3. Click "Publish"
4. Visit https://riepu.fi
5. Your article should be live!

### Test 3: Schedule Article

1. Create or edit an article
2. Click "Publish" → Select "Schedule for later"
3. Choose a future date/time
4. Click "Publish"
5. Go to WordPress admin → Posts
6. Article should show as "Scheduled"

## WordPress Post Format

Articles are published with:
- **Title**: From article title
- **Content**: Markdown converted to HTML
- **Tags**: Automatically created if they don't exist
- **Categories**: Automatically created if they don't exist
- **Author**: Attributed to the WordPress user

## Markdown to WordPress

The system converts Markdown to HTML before publishing:

| Markdown | WordPress HTML |
|----------|---------------|
| `# Heading` | `<h1>Heading</h1>` |
| `**bold**` | `<strong>bold</strong>` |
| `*italic*` | `<em>italic</em>` |
| `[link](url)` | `<a href="url">link</a>` |
| ``` code ``` | `<pre><code>code</code></pre>` |

## Security Best Practices

1. **Use Application Passwords**: Never use your main WordPress password
2. **Revoke Unused Passwords**: Regularly review and revoke old app passwords
3. **Use HTTPS**: Always use HTTPS for WordPress (already done ✅)
4. **Limit Permissions**: Create a WordPress user with only Editor or Author role if you don't need full admin access
5. **Keep WordPress Updated**: Regularly update WordPress and plugins

## Creating Limited User (Optional)

If you want to use a dedicated user instead of admin:

1. Go to WordPress admin → **Users → Add New**
2. Create new user:
   - Username: `riepu_writer`
   - Email: `writer@riepu.fi`
   - Role: **Editor** (can publish and manage posts)
3. Generate application password for this user
4. Update service configuration to use this user

## API Endpoints Used

The application uses these WordPress REST API endpoints:

- `POST /wp-json/wp/v2/posts` - Create post
- `POST /wp-json/wp/v2/posts/{id}` - Update post
- `DELETE /wp-json/wp/v2/posts/{id}` - Delete post
- `GET /wp-json/wp/v2/tags` - Get/search tags
- `POST /wp-json/wp/v2/tags` - Create tag
- `GET /wp-json/wp/v2/categories` - Get/search categories
- `POST /wp-json/wp/v2/categories` - Create category

## Support

If you encounter issues:

1. Check application logs:
   ```bash
   journalctl -u riepu-write -f
   ```

2. Test WordPress connection:
   ```bash
   curl https://write.riepu.fi/api/wordpress/test
   ```

3. Check WordPress error logs (usually in `wp-content/debug.log`)

## Resources

- [WordPress REST API Handbook](https://developer.wordpress.org/rest-api/)
- [Application Passwords Documentation](https://make.wordpress.org/core/2020/11/05/application-passwords-integration-guide/)
- [WordPress REST API Authentication](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/)

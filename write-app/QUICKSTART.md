# 🚀 Quick Start Guide - write.riepu.fi

Get your writing system up and running in 5 minutes!

## Prerequisites Checklist

- [ ] VPS server at 172.245.118.28
- [ ] SSH access (root@172.245.118.28)
- [ ] PostgreSQL running with riepu_reviews database
- [ ] Google Drive credentials at /root/riepu-complete-system/review-bot/
- [ ] WordPress admin access to riepu.fi
- [ ] Cloudflare tunnel configured

## 5-Minute Setup

### Step 1: Upload Files (1 min)

From your local machine:

```bash
cd write-app
scp -r * root@172.245.118.28:/root/riepu-complete-system/write-app/
```

### Step 2: Deploy (2 min)

SSH to server and run deployment:

```bash
ssh root@172.245.118.28
cd /root/riepu-complete-system/write-app
chmod +x deploy.sh
./deploy.sh
```

Follow the prompts. When asked about Cloudflare, add this to `/etc/cloudflared/config.yml`:

```yaml
  - hostname: write.riepu.fi
    service: http://localhost:8003
```

Then restart cloudflared:
```bash
sudo systemctl restart cloudflared
```

### Step 3: Configure WordPress (1 min)

1. Go to WordPress admin → Users → Profile
2. Scroll to "Application Passwords"
3. Create new password named "Riepu Writer"
4. Copy the generated password (remove spaces)

Edit service file:
```bash
sudo nano /etc/systemd/system/riepu-write.service
```

Update these lines:
```
Environment="WORDPRESS_USERNAME=your-username"
Environment="WORDPRESS_PASSWORD=your-app-password"
Environment="SECRET_KEY=change-this-to-random-string"
```

Restart:
```bash
sudo systemctl daemon-reload
sudo systemctl restart riepu-write
```

### Step 4: Test (1 min)

```bash
# Test the service
curl http://localhost:8003

# Test WordPress connection
curl http://localhost:8003/api/wordpress/test

# Check service status
sudo systemctl status riepu-write
```

### Step 5: Use It! 🎉

Visit https://write.riepu.fi

- Click "New Article"
- Write in Markdown
- Save to Drive
- Publish to WordPress

## Common Commands

```bash
# View live logs
journalctl -u riepu-write -f

# Restart service
sudo systemctl restart riepu-write

# Check status
sudo systemctl status riepu-write

# Test installation
cd /root/riepu-complete-system/write-app
source venv/bin/activate
python test_installation.py
```

## Troubleshooting

**Can't access write.riepu.fi?**
```bash
sudo systemctl restart cloudflared
```

**Service not starting?**
```bash
journalctl -u riepu-write -n 50
```

**WordPress not working?**
- Check WordPress setup guide: `WORDPRESS_SETUP.md`
- Verify credentials in service file
- Test: `curl http://localhost:8003/api/wordpress/test`

**Google Drive errors?**
```bash
ls -la /root/riepu-complete-system/review-bot/token.pickle
ls -la /root/riepu-complete-system/review-bot/credentials.json
```

## What's Next?

1. ✍️ Write your first article
2. 📝 Test markdown features
3. ☁️ Test Google Drive backup
4. 🚀 Publish to WordPress
5. 📅 Try scheduled publishing

## Need Help?

- Read `README.md` for detailed documentation
- Read `WORDPRESS_SETUP.md` for WordPress configuration
- Check logs: `journalctl -u riepu-write -f`
- Test installation: `python test_installation.py`

---

**You're all set! Happy writing! 📝✨**

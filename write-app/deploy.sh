#!/bin/bash

# Deployment script for write.riepu.fi
# Run this on your VPS server

set -e

echo "🚀 Deploying write.riepu.fi..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/root/riepu-complete-system/write-app"
VENV_DIR="$APP_DIR/venv"
SERVICE_NAME="riepu-write"

# Step 1: Create directory if it doesn't exist
echo -e "${YELLOW}[1/8] Creating application directory...${NC}"
mkdir -p "$APP_DIR"
cd "$APP_DIR"

# Step 2: Copy files (assuming you've uploaded them)
echo -e "${YELLOW}[2/8] Files should be in: $APP_DIR${NC}"
echo "Please ensure all files are uploaded before continuing."

# Step 3: Create virtual environment
echo -e "${YELLOW}[3/8] Creating virtual environment...${NC}"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Step 4: Install dependencies
echo -e "${YELLOW}[4/8] Installing Python dependencies...${NC}"
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 5: Create database tables
echo -e "${YELLOW}[5/8] Creating database tables...${NC}"
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✓ Database tables created')"
echo -e "${GREEN}✓ Database tables ready${NC}"

# Step 6: Install systemd service
echo -e "${YELLOW}[6/8] Installing systemd service...${NC}"
sudo cp riepu-write.service /etc/systemd/system/
sudo systemctl daemon-reload
echo -e "${GREEN}✓ Service installed${NC}"

# Step 7: Update Cloudflare Tunnel config
echo -e "${YELLOW}[7/8] Cloudflare Tunnel Configuration${NC}"
echo "Please add the following to /etc/cloudflared/config.yml:"
echo ""
echo "  - hostname: write.riepu.fi"
echo "    service: http://localhost:8003"
echo ""
echo "Then restart cloudflared: sudo systemctl restart cloudflared"
echo -e "${YELLOW}Press Enter when done...${NC}"
read

# Step 8: Start the service
echo -e "${YELLOW}[8/8] Starting service...${NC}"
sudo systemctl enable $SERVICE_NAME
sudo systemctl restart $SERVICE_NAME
echo -e "${GREEN}✓ Service started${NC}"

# Check service status
echo ""
echo -e "${YELLOW}Service Status:${NC}"
sudo systemctl status $SERVICE_NAME --no-pager -l

# Final instructions
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✓ Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Your write.riepu.fi service should now be running!"
echo ""
echo "Useful commands:"
echo "  - View logs: journalctl -u $SERVICE_NAME -f"
echo "  - Restart service: sudo systemctl restart $SERVICE_NAME"
echo "  - Stop service: sudo systemctl stop $SERVICE_NAME"
echo "  - Check status: sudo systemctl status $SERVICE_NAME"
echo ""
echo "Access your app at: https://write.riepu.fi"
echo ""
echo -e "${YELLOW}Don't forget to:${NC}"
echo "  1. Update WordPress credentials in /etc/systemd/system/riepu-write.service"
echo "  2. Change SECRET_KEY in the service file"
echo "  3. Test the application and check logs"
echo ""

#!/bin/bash
echo "=== TechnoBot Setup for Raspberry Pi 5 ==="

sudo apt update && sudo apt install -y \
  python3-pip python3-venv \
  portaudio19-dev espeak espeak-data \
  libopencv-dev python3-opencv \
  libatlas-base-dev libjasper-dev \
  flac ffmpeg

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set your API keys:
echo "export ANTHROPIC_API_KEY='your-key-here'" >> ~/.bashrc
echo "export PICOVOICE_ACCESS_KEY='your-key-here'" >> ~/.bashrc

# Auto-start on boot:
sudo bash -c "cat > /etc/systemd/system/technobot.service << EOF
[Unit]
Description=TechnoBot Industrial Assistant
After=network.target

[Service]
ExecStart=/home/pi/technobot/venv/bin/python /home/pi/technobot/app.py
WorkingDirectory=/home/pi/technobot
User=pi
Restart=always

[Install]
WantedBy=multi-user.target
EOF"

sudo systemctl enable technobot
echo "=== Setup complete! Run: source venv/bin/activate && python app.py ==="
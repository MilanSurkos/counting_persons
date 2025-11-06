# Person Counter System

AI-powered person counting system for Raspberry Pi 4 with VPS integration. Detects and counts people using camera and YOLO v8, then sends real-time data to a remote server for monitoring.

## 🎯 Features

- **Real-time person detection** using YOLO v8 AI model
- **Multiple camera support**: USB cameras, Raspberry Pi Camera Module, IP cameras
- **Live video preview** with bounding boxes and count overlay
- **Automatic data transmission** to VPS server
- **Web dashboard** for monitoring multiple devices
- **Configurable detection threshold** and update intervals
- **Error handling and retry logic** for reliable operation
- **Easy setup** with automated installation script

## 📋 System Requirements

### Raspberry Pi (Edge Device)
- Raspberry Pi 4 (4GB+ RAM recommended)
- Raspberry Pi OS (64-bit recommended)
- Camera (USB webcam, Pi Camera Module, or IP camera)
- Python 3.7+
- Internet connection

### VPS Server
- Linux server with public IP
- Python 3.7+
- Port 5000 open (or your chosen port)

## 🚀 Quick Start

### Part 1: Setup VPS Server

1. **SSH into your VPS:**
   ```bash
   ssh user@your-vps-ip
   ```

2. **Clone or upload the project:**
   ```bash
   git clone <repository-url>
   cd counting_persons
   ```

3. **Install dependencies:**
   ```bash
   pip install flask flask-cors
   ```

4. **Set API key (optional):**
   ```bash
   export VPS_API_KEY="your_secret_api_key"
   ```

5. **Start the server:**
   ```bash
   python vps_server_example.py
   ```

6. **Access dashboard:**
   - Open browser: `http://your-vps-ip:5000`
   - You should see the dashboard (empty initially)

### Part 2: Setup Raspberry Pi

1. **Clone the project:**
   ```bash
   git clone <repository-url>
   cd counting_persons
   ```

2. **Run installation script:**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

3. **Configure settings:**
   ```bash
   nano .env
   ```
   
   Update these values:
   ```ini
   VPS_SERVER_URL=http://your-vps-ip:5000
   VPS_API_KEY=your_secret_api_key
   CAMERA_SOURCE=0  # 0 for USB camera
   DEVICE_ID=raspberry_pi_entrance
   LOCATION=main_entrance
   ```

4. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

5. **Test connection:**
   ```bash
   python test_connection.py
   ```

6. **Start person counter:**
   ```bash
   python person_counter.py
   ```

## 📁 Project Structure

```
counting_persons/
├── person_counter.py          # Main script (runs on Raspberry Pi)
├── vps_sender.py              # VPS communication module
├── vps_server_example.py      # Flask server (runs on VPS)
├── config.py                  # Configuration management
├── test_connection.py         # Connection testing script
├── requirements.txt           # Python dependencies
├── install.sh                 # Automated installation script
├── .env.example              # Configuration template
└── README.md                 # This file
```

## ⚙️ Configuration

### Environment Variables (.env)

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `VPS_SERVER_URL` | VPS server address | `http://localhost:5000` | `http://192.168.1.100:5000` |
| `VPS_API_KEY` | API authentication key | `default_key` | `my_secret_key_123` |
| `CAMERA_SOURCE` | Camera input source | `0` | `0`, `picamera`, or `rtsp://...` |
| `CAMERA_WIDTH` | Video width | `640` | `1280` |
| `CAMERA_HEIGHT` | Video height | `480` | `720` |
| `CAMERA_FPS` | Frames per second | `30` | `15` |
| `CONFIDENCE_THRESHOLD` | Detection confidence (0-1) | `0.5` | `0.6` |
| `UPDATE_INTERVAL` | Seconds between VPS updates | `5` | `10` |
| `DEVICE_ID` | Unique device identifier | `raspberry_pi_default` | `rpi_entrance_1` |
| `LOCATION` | Device location description | `unknown` | `main_entrance` |
| `DEBUG` | Enable debug logging | `false` | `true` |

### Camera Sources

**USB Camera:**
```ini
CAMERA_SOURCE=0  # First USB camera
CAMERA_SOURCE=1  # Second USB camera
```

**Raspberry Pi Camera Module:**
```ini
CAMERA_SOURCE=picamera
```

**IP Camera (RTSP):**
```ini
CAMERA_SOURCE=rtsp://username:password@192.168.1.50:554/stream
```

## 🎮 Usage

### Running on Raspberry Pi

**Start the counter:**
```bash
source venv/bin/activate
python person_counter.py
```

**Keyboard controls:**
- `q` - Quit the program
- `s` - Send data to VPS immediately (manual trigger)

**Run as background service:**
```bash
nohup python person_counter.py > output.log 2>&1 &
```

**Stop background process:**
```bash
pkill -f person_counter.py
```

### VPS Server Endpoints

**API Endpoints:**

- `POST /api/count` - Receive count data from devices
  ```json
  {
    "device_id": "rpi_1",
    "location": "entrance",
    "count": 5,
    "timestamp": "2024-11-05T15:30:00"
  }
  ```

- `GET /api/devices` - List all devices
- `GET /api/device/<device_id>` - Get specific device data
- `GET /api/total` - Get total count across all devices
- `GET /api/health` - Server health check
- `GET /` - Web dashboard

**Example API calls:**
```bash
# Get all devices
curl http://your-vps-ip:5000/api/devices

# Get total count
curl http://your-vps-ip:5000/api/total

# Get specific device
curl http://your-vps-ip:5000/api/device/raspberry_pi_1
```

## 🔧 Troubleshooting

### Camera Issues

**Camera not detected:**
```bash
# List USB cameras
v4l2-ctl --list-devices

# Test camera
raspistill -o test.jpg  # For Pi Camera
```

**Permission denied:**
```bash
sudo usermod -a -G video $USER
# Then log out and back in
```

### Connection Issues

**Cannot reach VPS:**
1. Check VPS server is running
2. Verify VPS_SERVER_URL in `.env`
3. Check firewall rules on VPS:
   ```bash
   sudo ufw allow 5000
   ```
4. Test with ping:
   ```bash
   ping your-vps-ip
   ```

**API key errors:**
- Ensure VPS_API_KEY matches on both Raspberry Pi and VPS server

### Performance Issues

**Low FPS on Raspberry Pi:**
- Lower camera resolution in `.env`:
  ```ini
  CAMERA_WIDTH=320
  CAMERA_HEIGHT=240
  ```
- Increase update interval:
  ```ini
  UPDATE_INTERVAL=10
  ```

**YOLO model too slow:**
- Already using YOLOv8 Nano (fastest)
- Consider reducing confidence threshold
- Process every Nth frame instead of all frames

### Model Download Issues

**YOLO model fails to download:**
```bash
# Manual download
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

## 🔒 Security Recommendations

1. **Change default API key:**
   ```bash
   # Generate random key
   openssl rand -hex 32
   ```

2. **Use HTTPS on VPS:**
   - Set up nginx reverse proxy with SSL
   - Use Let's Encrypt for free certificates

3. **Firewall configuration:**
   ```bash
   sudo ufw allow 22      # SSH
   sudo ufw allow 5000    # Application
   sudo ufw enable
   ```

4. **Don't commit .env file:**
   - Already in .gitignore
   - Never share API keys publicly

## 📊 Performance Tips

### For Raspberry Pi 4:
- Use 64-bit OS for better performance
- Overclock CPU (safely): `sudo raspi-config` → Performance Options
- Enable GPU memory: Add `gpu_mem=256` to `/boot/config.txt`
- Use lightweight desktop or CLI only

### For Better Accuracy:
- Good lighting is crucial
- Position camera at head height
- Avoid backlighting (windows behind people)
- Higher resolution if Pi can handle it

## 🛠️ Advanced Configuration

### Running as System Service

Create `/etc/systemd/system/person-counter.service`:
```ini
[Unit]
Description=Person Counter Service
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/counting_persons
Environment="PATH=/home/pi/counting_persons/venv/bin"
ExecStart=/home/pi/counting_persons/venv/bin/python person_counter.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable person-counter
sudo systemctl start person-counter
sudo systemctl status person-counter
```

### Multiple Devices

Run multiple Raspberry Pis with different `DEVICE_ID` and `LOCATION`:
- Device 1: `DEVICE_ID=rpi_entrance` `LOCATION=main_entrance`
- Device 2: `DEVICE_ID=rpi_exit` `LOCATION=main_exit`

All will report to the same VPS dashboard.

## 📝 License

MIT License - Feel free to use and modify for your projects.

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📧 Support

For issues or questions:
1. Check troubleshooting section above
2. Review configuration settings
3. Test with `test_connection.py`
4. Enable DEBUG mode in `.env` for verbose logging

---

**Built with:**
- Python 3
- OpenCV
- YOLO v8 (Ultralytics)
- Flask
- Raspberry Pi 4

**Happy counting! 📹👥**
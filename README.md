# BART Alert Notifier

A Python-based monitoring system that tracks BART (Bay Area Rapid Transit) service alerts and sends email notifications when new alerts are detected.

## Features

- 🚇 **Real-time Monitoring**: Checks BART advisories every 15 minutes
- 📧 **Email Notifications**: Sends detailed email alerts for new service disruptions
- 🌐 **Web Interface**: Simple web UI to view active alerts and history
- 💾 **SQLite Database**: Stores complete alert history locally
- 🔧 **Configurable**: Easy configuration via JSON file

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Email Settings
Edit `config.json` and update your Yahoo email credentials:

```json
{
    "email": {
        "smtp_server": "smtp.mail.yahoo.com",
        "smtp_port": 587,
        "sender_email": "your_email@yahoo.com",
        "sender_password": "your_app_password",
        "recipient_email": "your_email@yahoo.com"
    }
}
```

**Important**: For Yahoo Mail, you need to:
1. Enable 2-factor authentication on your Yahoo account
2. Generate an App Password (not your regular password)
3. Use the App Password in the configuration

### 3. Run the System
```bash
python main.py
```

This will start both the monitoring system and web interface.

## Usage

### Web Interface
- **Home Page**: http://127.0.0.1:5000 - View active alerts
- **History Page**: http://127.0.0.1:5000/history - View all past alerts with filtering

### Email Notifications
- Automatically sent when new alerts are detected
- Contains full alert details with HTML formatting
- Includes alert type, description, and timestamps

### Monitoring
- Checks BART advisories every 15 minutes
- Stores all alerts in local SQLite database
- Tracks alert lifecycle (active/resolved)
- Logs all activity to `bart_monitor.log`

## File Structure

```
BART_Notifier/
├── main.py              # Main application runner
├── monitor.py           # Core monitoring logic
├── scraper.py           # BART website scraper
├── database.py          # SQLite database operations
├── email_notifier.py    # Email notification system
├── web_ui.py           # Flask web interface
├── config.json         # Configuration file
├── requirements.txt    # Python dependencies
├── templates/
│   ├── index.html      # Home page template
│   └── history.html    # History page template
├── bart_alerts.db      # SQLite database (created automatically)
└── bart_monitor.log    # Application logs
```

## Configuration Options

### Email Settings
- `smtp_server`: SMTP server (Yahoo: smtp.mail.yahoo.com)
- `smtp_port`: SMTP port (usually 587)
- `sender_email`: Your email address
- `sender_password`: Your app password
- `recipient_email`: Where to send alerts

### Monitoring Settings
- `check_interval_minutes`: How often to check for alerts (default: 15)
- `bart_url`: BART advisories URL (default: https://www.bart.gov/schedules/advisories)

## Troubleshooting

### Email Issues
- Ensure you're using an App Password, not your regular password
- Check that 2-factor authentication is enabled
- Verify SMTP settings for your email provider

### Web Interface Issues
- Default port is 5000, ensure it's not in use by another application
- Check firewall settings if accessing from another device

### Monitoring Issues
- Check `bart_monitor.log` for detailed error messages
- Ensure internet connection is stable
- BART website structure may change, requiring scraper updates

## Stopping the System

Press `Ctrl+C` in the terminal to gracefully stop both the monitoring and web interface.

## License

This project is for personal use. Please respect BART's website terms of service when using this tool.
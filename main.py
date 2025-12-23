#!/usr/bin/env python3
"""
BART Alert Notifier
Main application runner that starts both the monitoring system and web UI
"""

import threading
import time
import sys
from monitor import BARTMonitor
from web_ui import app

def run_web_ui():
    """Run the Flask web UI"""
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)

def main():
    print("🚇 BART Alert Notifier Starting...")
    print("=" * 50)
    
    # Initialize monitor
    monitor = BARTMonitor()
    
    try:
        # Start monitoring in background
        print("Starting alert monitoring...")
        monitor.start_monitoring()
        
        # Start web UI in background thread
        print("Starting web interface...")
        web_thread = threading.Thread(target=run_web_ui, daemon=True)
        web_thread.start()
        
        print("\n✅ System is now running!")
        print("📊 Web Interface: http://127.0.0.1:5000")
        print("⏰ Checking for alerts every 15 minutes")
        print("📧 Email notifications enabled")
        print("\nPress Ctrl+C to stop the system")
        print("=" * 50)
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down BART Alert Notifier...")
        monitor.stop_monitoring()
        print("✅ System stopped successfully")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        monitor.stop_monitoring()
        sys.exit(1)

if __name__ == "__main__":
    main()
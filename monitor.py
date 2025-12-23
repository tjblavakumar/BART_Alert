import json
import time
import logging
import threading
from datetime import datetime
from scraper import BARTScraper
from database import AlertDatabase
from email_notifier import EmailNotifier

class BARTMonitor:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.load_config()
        self.setup_logging()
        
        self.db = AlertDatabase()
        self.scraper = BARTScraper(self.config['monitoring']['bart_url'])
        self.email_notifier = EmailNotifier(**self.config['email'])
        
        self.running = False
        self.monitor_thread = None
    
    def load_config(self):
        """Load configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            logging.error(f"Config file {self.config_path} not found")
            raise
        except json.JSONDecodeError:
            logging.error(f"Invalid JSON in config file {self.config_path}")
            raise
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bart_monitor.log'),
                logging.StreamHandler()
            ]
        )
    
    def check_alerts(self):
        """Check for new alerts and process them"""
        logging.info("Checking for BART alerts...")
        
        try:
            # Fetch current alerts
            current_alerts = self.scraper.fetch_alerts()
            logging.info(f"Found {len(current_alerts)} alerts on BART website")
            
            if not current_alerts:
                logging.info("No alerts found on website")
                return
            
            # Process alerts and check for new ones
            new_alerts = []
            current_hashes = []
            
            for alert in current_alerts:
                alert_hash = self.db.get_alert_hash(alert['title'], alert['description'])
                current_hashes.append(alert_hash)
                
                is_new = self.db.add_or_update_alert(
                    alert['title'], 
                    alert['description'], 
                    alert['type']
                )
                
                if is_new:
                    new_alerts.append(alert)
                    logging.info(f"New alert detected: {alert['title']}")
            
            # Deactivate alerts that are no longer present
            self.db.deactivate_missing_alerts(current_hashes)
            
            # Send email notification for new alerts
            if new_alerts:
                logging.info(f"Sending email notification for {len(new_alerts)} new alerts")
                success = self.email_notifier.send_alert_email(new_alerts)
                if success:
                    logging.info("Email notification sent successfully")
                else:
                    logging.error("Failed to send email notification")
            else:
                logging.info("No new alerts to notify about")
                
        except Exception as e:
            logging.error(f"Error during alert check: {e}")
    
    def start_monitoring(self):
        """Start the monitoring loop in a separate thread"""
        if self.running:
            logging.warning("Monitor is already running")
            return
        
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logging.info("BART monitor started")
    
    def stop_monitoring(self):
        """Stop the monitoring loop"""
        self.running = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2)  # Wait max 2 seconds
        logging.info("BART monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        interval_seconds = self.config['monitoring']['check_interval_minutes'] * 60
        
        # Run initial check
        self.check_alerts()
        
        while self.running:
            try:
                # Sleep in small chunks to allow quick shutdown
                for _ in range(interval_seconds):
                    if not self.running:
                        return
                    time.sleep(1)
                
                if self.running:
                    self.check_alerts()
            except KeyboardInterrupt:
                logging.info("Monitor interrupted by user")
                break
            except Exception as e:
                logging.error(f"Error in monitor loop: {e}")
                # Sleep in chunks for quick shutdown on error too
                for _ in range(60):
                    if not self.running:
                        return
                    time.sleep(1)
    
    def get_status(self):
        """Get current monitor status"""
        active_alerts = self.db.get_active_alerts()
        return {
            'running': self.running,
            'active_alerts_count': len(active_alerts),
            'check_interval_minutes': self.config['monitoring']['check_interval_minutes'],
            'last_check': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

if __name__ == "__main__":
    monitor = BARTMonitor()
    
    try:
        print("Starting BART Alert Monitor...")
        print("Press Ctrl+C to stop")
        
        monitor.start_monitoring()
        
        # Keep main thread alive
        while monitor.running:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping monitor...")
        monitor.stop_monitoring()
        print("Monitor stopped")
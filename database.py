import sqlite3
import hashlib
from datetime import datetime
from typing import List, Dict, Optional

class AlertDatabase:
    def __init__(self, db_path: str = "bart_alerts.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with alerts table"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_hash TEXT UNIQUE,
                    title TEXT,
                    description TEXT,
                    alert_type TEXT,
                    first_seen TIMESTAMP,
                    last_seen TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            conn.commit()
    
    def get_alert_hash(self, title: str, description: str) -> str:
        """Generate unique hash for alert based on title and description"""
        content = f"{title}{description}".encode('utf-8')
        return hashlib.md5(content).hexdigest()
    
    def add_or_update_alert(self, title: str, description: str, alert_type: str) -> bool:
        """Add new alert or update existing one. Returns True if it's a new alert."""
        alert_hash = self.get_alert_hash(title, description)
        now = datetime.now()
        
        with sqlite3.connect(self.db_path) as conn:
            # Check if alert exists
            cursor = conn.execute(
                "SELECT id, is_active FROM alerts WHERE alert_hash = ?", 
                (alert_hash,)
            )
            existing = cursor.fetchone()
            
            if existing:
                # Update last_seen and reactivate if needed
                conn.execute("""
                    UPDATE alerts 
                    SET last_seen = ?, is_active = 1 
                    WHERE alert_hash = ?
                """, (now, alert_hash))
                return not existing[1]  # Return True if was inactive
            else:
                # Insert new alert
                conn.execute("""
                    INSERT INTO alerts (alert_hash, title, description, alert_type, first_seen, last_seen)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (alert_hash, title, description, alert_type, now, now))
                return True
    
    def deactivate_missing_alerts(self, current_alert_hashes: List[str]):
        """Mark alerts as inactive if they're not in current list"""
        if not current_alert_hashes:
            return
        
        placeholders = ','.join(['?' for _ in current_alert_hashes])
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(f"""
                UPDATE alerts 
                SET is_active = 0 
                WHERE alert_hash NOT IN ({placeholders}) AND is_active = 1
            """, current_alert_hashes)
    
    def get_active_alerts(self) -> List[Dict]:
        """Get all currently active alerts"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM alerts 
                WHERE is_active = 1 
                ORDER BY first_seen DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_alerts(self, limit: int = 100) -> List[Dict]:
        """Get all alerts with limit"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM alerts 
                ORDER BY first_seen DESC 
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
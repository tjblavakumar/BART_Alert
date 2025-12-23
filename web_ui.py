from flask import Flask, render_template, jsonify
from database import AlertDatabase
import json
from datetime import datetime

app = Flask(__name__)
db = AlertDatabase()

@app.route('/')
def index():
    """Main dashboard showing active alerts"""
    active_alerts = db.get_active_alerts()
    
    return render_template('index.html', 
                         active_alerts=active_alerts,
                         current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/history')
def history():
    """History page showing all alerts"""
    all_alerts = db.get_all_alerts(200)  # Show more alerts in history
    
    return render_template('history.html',
                         all_alerts=all_alerts)

@app.route('/api/alerts')
def api_alerts():
    """API endpoint for alerts data"""
    active_alerts = db.get_active_alerts()
    return jsonify({
        'active_count': len(active_alerts),
        'alerts': active_alerts
    })

@app.route('/api/status')
def api_status():
    """API endpoint for system status"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        return jsonify({
            'status': 'running',
            'check_interval': config['monitoring']['check_interval_minutes'],
            'last_check': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
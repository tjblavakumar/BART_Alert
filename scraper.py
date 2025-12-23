import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import logging

class BARTScraper:
    def __init__(self, url: str):
        self.url = url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_alerts(self) -> List[Dict[str, str]]:
        """Fetch current alerts from BART website"""
        try:
            response = self.session.get(self.url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            alerts = []
            
            # Look for alert containers - BART uses different structures
            alert_containers = soup.find_all(['div', 'article'], class_=lambda x: x and any(
                keyword in x.lower() for keyword in ['alert', 'advisory', 'notice', 'service']
            ))
            
            if not alert_containers:
                # Fallback: look for common alert patterns
                alert_containers = soup.find_all(['div', 'p', 'article'], string=lambda text: 
                    text and any(keyword in text.lower() for keyword in ['delay', 'disruption', 'service', 'alert'])
                )
            
            for container in alert_containers:
                title = self._extract_title(container)
                description = self._extract_description(container)
                
                # Skip escalator-related alerts
                if self._is_escalator_alert(title, description):
                    continue
                    
                alert_type = self._determine_alert_type(title, description)
                
                if title and description:
                    alerts.append({
                        'title': title.strip(),
                        'description': description.strip(),
                        'type': alert_type
                    })
            
            # Remove duplicates
            seen = set()
            unique_alerts = []
            for alert in alerts:
                alert_key = (alert['title'], alert['description'])
                if alert_key not in seen:
                    seen.add(alert_key)
                    unique_alerts.append(alert)
            
            logging.info(f"Found {len(unique_alerts)} unique alerts (escalator alerts filtered)")
            return unique_alerts
            
        except requests.RequestException as e:
            logging.error(f"Error fetching BART alerts: {e}")
            return []
        except Exception as e:
            logging.error(f"Error parsing BART alerts: {e}")
            return []
    
    def _extract_title(self, container) -> str:
        """Extract title from alert container"""
        # Try different title selectors
        title_selectors = ['h1', 'h2', 'h3', 'h4', '.title', '.alert-title', 'strong']
        
        for selector in title_selectors:
            title_elem = container.find(selector)
            if title_elem:
                return title_elem.get_text().strip()
        
        # Fallback: use first line of text
        text = container.get_text().strip()
        if text:
            return text.split('\n')[0][:100]
        
        return "BART Alert"
    
    def _extract_description(self, container) -> str:
        """Extract description from alert container"""
        # Get all text and clean it
        text = container.get_text().strip()
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return ' '.join(lines)[:500]  # Limit description length
    
    def _determine_alert_type(self, title: str, description: str) -> str:
        """Determine alert type based on content"""
        content = f"{title} {description}".lower()
        
        if any(word in content for word in ['delay', 'delayed', 'slow']):
            return 'delay'
        elif any(word in content for word in ['cancel', 'cancelled', 'suspend']):
            return 'cancellation'
        elif any(word in content for word in ['maintenance', 'repair', 'work']):
            return 'maintenance'
        elif any(word in content for word in ['emergency', 'incident', 'medical']):
            return 'emergency'
        else:
            return 'general'
    
    def _is_escalator_alert(self, title: str, description: str) -> bool:
        """Check if alert is escalator-related and should be ignored"""
        content = f"{title} {description}".lower()
        escalator_keywords = ['escalator', 'escalators', 'moving walkway', 'moving stairs']
        rss_keywords = ['rss', 'rss feed']
        
        return any(keyword in content for keyword in escalator_keywords + rss_keywords)
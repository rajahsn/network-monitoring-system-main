import re
import urllib.parse
from typing import Dict, List, Tuple, Any
import pickle
import os

import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


class ScamDetectionService:
    """Service for detecting scam/fraud in text, emails, and URLs using ML."""
    
    # Known suspicious keywords and patterns
    SUSPICIOUS_KEYWORDS = [
        'urgent', 'immediate action', 'verify account', 'suspended', 'limited time',
        'congratulations', 'winner', 'lottery', 'prize', 'free', 'click here',
        'act now', 'expire', 'verify', 'update', 'confirm', 'login',
        'bank', 'paypal', 'password', 'credit card', 'ssn', 'social security',
        'inheritance', 'million dollars', 'wire transfer', 'western union',
        'nigerian prince', 'lottery winner', 'cash prize', 'risk free',
        'guaranteed', 'no obligation', 'call now', 'order now', 'special promotion',
        'you won', 'selected', 'eligible', 'claim', 'verify identity',
        'account locked', 'unusual activity', 'suspicious login', 'reset password'
    ]
    
    SUSPICIOUS_URL_PATTERNS = [
        r'bit\.ly|tinyurl|t\.co|goo\.gl|ow\.ly',  # URL shorteners
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}',  # IP addresses
        r'\.tk$|\.ml$|\.ga$|\.cf$',  # Suspicious TLDs
        r'paypal\.\w+\.(?:com|net|org)',  # Typosquatting
        r'amazon-\w+\.(?:com|net)',  # Fake Amazon domains
        r'apple-\w+\.(?:com|net)',  # Fake Apple domains
        r'google-\w+\.(?:com|net)',  # Fake Google domains
        r'facebook-\w+\.(?:com|net)',  # Fake Facebook domains
        r'microsoft-\w+\.(?:com|net)',  # Fake Microsoft domains
        r'bankofamerica-\w+\.(?:com|net)',  # Fake banking domains
        r'chase-\w+\.(?:com|net)',  # Fake Chase domains
        r'wellsfargo-\w+\.(?:com|net)',  # Fake Wells Fargo domains
        r'\.xyz\/|\.top\/|\.club\/',  # Spam TLDs in path
        r'%[0-9a-fA-F]{2}',  # URL encoding abuse
        r'@',  # User info in URL (phishing technique)
    ]
    
    PHISHING_INDICATORS = [
        r'password\s*[:=]',  # Password fields in URLs
        r'login\s*[:=]',  # Login fields in URLs
        r'token\s*[:=]',  # Token exposure
        r'session\s*[:=]',  # Session exposure
        r'account\s*number',  # Account numbers
        r'credit\s*card',  # Credit card info
        r'cvv|ccv',  # CVV codes
    ]
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.pipeline = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the ML model with pre-trained data or train a basic model."""
        # Training data: (text, label) where label 1 = spam/scam, 0 = legitimate
        training_data = [
            # Spam/Scam examples
            ("Congratulations! You've won a $1000 gift card. Click here to claim now!", 1),
            ("URGENT: Your account will be suspended. Verify your information immediately.", 1),
            ("You are the lucky winner of our lottery! Contact us to claim your prize.", 1),
            ("Act now! Limited time offer. Get rich quick with this amazing opportunity!", 1),
            ("Verify your PayPal account now or it will be closed within 24 hours.", 1),
            ("Your bank account has been compromised. Click this link to secure it.", 1),
            ("Free iPhone giveaway! Just enter your credit card details for shipping.", 1),
            ("Inherited $10 million from a distant relative. Wire transfer fee needed.", 1),
            ("Nigerian prince needs your help transferring funds. You'll get 30%!", 1),
            ("Suspicious activity detected on your account. Login to verify immediately.", 1),
            ("Amazon order confirmation - $999.99 charged. Click to dispute.", 1),
            ("Your package delivery failed. Click here to reschedule and pay fee.", 1),
            ("IRS notice: You owe $5000 in back taxes. Pay immediately to avoid arrest.", 1),
            ("You've been selected for a cash reward! No obligation, risk free!", 1),
            ("Update your account information now or lose access permanently.", 1),
            ("Unusual login attempt detected from Russia. Verify your identity now.", 1),
            ("Your Netflix subscription is expiring. Update payment info immediately.", 1),
            ("Security alert: Multiple failed login attempts. Reset your password now.", 1),
            ("Exclusive deal! 90% off luxury watches. Act fast, limited stock!", 1),
            ("Make $5000/week working from home! No experience needed. Guaranteed!", 1),
            
            # Legitimate examples
            ("Your order #12345 has been shipped and will arrive on Tuesday.", 0),
            ("Meeting rescheduled to 3 PM tomorrow. Please confirm your availability.", 0),
            ("Thank you for your purchase. Here's your receipt and order details.", 0),
            ("Your monthly statement is now available for viewing.", 0),
            ("Reminder: Your dentist appointment is scheduled for Friday at 2 PM.", 0),
            ("The project deadline has been extended to next Monday.", 0),
            ("Please review the attached document and provide feedback by Thursday.", 0),
            ("Your password was changed successfully. If you didn't make this change, contact us.", 0),
            ("Welcome to our newsletter! Here's what you can expect from us.", 0),
            ("Your reservation at Downtown Grill is confirmed for Saturday 7 PM.", 0),
            ("Team lunch tomorrow at noon. Let me know if you can make it.", 0),
            ("The quarterly report is ready for review in the shared folder.", 0),
            ("Your subscription renewal is complete. Thank you for being a customer.", 0),
            ("Conference call details: Monday 10 AM. Dial-in number provided below.", 0),
            ("Your flight booking confirmation: AA1234 departing at 6:30 AM.", 0),
            ("Please find the attached invoice for services rendered in June.", 0),
            ("The software update has been installed successfully on your device.", 0),
            ("Your application has been received. We'll contact you within 5 business days.", 0),
            ("Library notice: The book you requested is now available for pickup.", 0),
            ("Your gym membership renewal is due next month. Current plan details enclosed.", 0),
        ]
        
        texts, labels = zip(*training_data)
        
        # Create and train the model pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                lowercase=True,
                stop_words='english',
                max_features=5000,
                ngram_range=(1, 2)
            )),
            ('classifier', MultinomialNB(alpha=0.1))
        ])
        
        self.pipeline.fit(texts, labels)
    
    def extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text using regex patterns."""
        url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        return url_pattern.findall(text)
    
    def analyze_url(self, url: str) -> Dict[str, Any]:
        """Analyze a URL for suspicious characteristics."""
        result = {
            'url': url,
            'is_suspicious': False,
            'risk_score': 0,
            'indicators': [],
            'domain': '',
            'recommendation': 'Safe'
        }
        
        # Parse URL
        try:
            parsed = urllib.parse.urlparse(url)
            result['domain'] = parsed.netloc
        except:
            result['domain'] = 'Unknown'
        
        # Check suspicious patterns
        for pattern in self.SUSPICIOUS_URL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                result['is_suspicious'] = True
                result['risk_score'] += 15
                result['indicators'].append(f"Matches pattern: {pattern}")
        
        # Check for phishing indicators in query params
        query = urllib.parse.parse_qs(parsed.query)
        for indicator in self.PHISHING_INDICATORS:
            for key, values in query.items():
                for value in values:
                    if re.search(indicator, f"{key}={value}", re.IGNORECASE):
                        result['is_suspicious'] = True
                        result['risk_score'] += 20
                        result['indicators'].append(f"Phishing indicator in URL: {indicator}")
        
        # Check for homograph attacks (similar looking characters)
        domain = parsed.netloc.lower()
        suspicious_chars = sum(1 for c in domain if ord(c) > 127)
        if suspicious_chars > 0:
            result['is_suspicious'] = True
            result['risk_score'] += 25
            result['indicators'].append("Potential homograph attack (non-ASCII characters in domain)")
        
        # Check for excessive subdomains
        subdomain_count = len([x for x in domain.split('.') if x])
        if subdomain_count > 4:
            result['risk_score'] += 10
            result['indicators'].append("Excessive subdomains (possible deceptive domain)")
        
        # Check URL length (suspicious if very long)
        if len(url) > 200:
            result['risk_score'] += 10
            result['indicators'].append("Unusually long URL")
        
        # Cap risk score at 100
        result['risk_score'] = min(result['risk_score'], 100)
        
        # Determine recommendation
        if result['risk_score'] >= 70:
            result['recommendation'] = 'High Risk - Avoid'
        elif result['risk_score'] >= 40:
            result['recommendation'] = 'Suspicious - Proceed with Caution'
        elif result['risk_score'] >= 20:
            result['recommendation'] = 'Low Risk - Verify Before Clicking'
        
        return result
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze text content for scam/fraud indicators."""
        result = {
            'text_preview': text[:200] + '...' if len(text) > 200 else text,
            'is_spam': False,
            'confidence': 0.0,
            'risk_score': 0,
            'suspicious_keywords': [],
            'urls_found': [],
            'url_analysis': [],
            'ml_prediction': {},
            'recommendation': 'Safe'
        }
        
        # ML Prediction
        prediction = self.pipeline.predict([text])[0]
        confidence = max(self.pipeline.predict_proba([text])[0])
        
        result['ml_prediction'] = {
            'is_spam': bool(prediction),
            'confidence': round(float(confidence) * 100, 2)
        }
        result['is_spam'] = bool(prediction)
        result['confidence'] = round(float(confidence) * 100, 2)
        
        # Check for suspicious keywords
        text_lower = text.lower()
        for keyword in self.SUSPICIOUS_KEYWORDS:
            if keyword in text_lower:
                result['suspicious_keywords'].append(keyword)
                result['risk_score'] += 5
        
        # Extract and analyze URLs
        urls = self.extract_urls(text)
        result['urls_found'] = urls
        
        for url in urls:
            url_analysis = self.analyze_url(url)
            result['url_analysis'].append(url_analysis)
            if url_analysis['is_suspicious']:
                result['risk_score'] += url_analysis['risk_score'] // 2
        
        # Additional heuristics
        # Check for excessive capitalization
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        if caps_ratio > 0.3:
            result['risk_score'] += 10
            result['suspicious_keywords'].append('EXCESSIVE CAPITALIZATION')
        
        # Check for multiple exclamation marks
        if text.count('!!') > 0:
            result['risk_score'] += 5
            result['suspicious_keywords'].append('MULTIPLE EXCLAMATION MARKS')
        
        # Check for dollar signs and numbers (money scams)
        if re.search(r'\$\d{3,}', text):
            result['risk_score'] += 10
            result['suspicious_keywords'].append('LARGE DOLLAR AMOUNTS')
        
        # Cap risk score
        result['risk_score'] = min(result['risk_score'], 100)
        
        # Override with ML if confidence is high
        if result['ml_prediction']['confidence'] > 80:
            if result['ml_prediction']['is_spam']:
                result['is_spam'] = True
        
        # Determine final recommendation
        if result['is_spam'] and result['risk_score'] >= 60:
            result['recommendation'] = 'High Risk - Likely Scam'
        elif result['is_spam'] or result['risk_score'] >= 40:
            result['recommendation'] = 'Suspicious - Verify Source'
        elif result['risk_score'] >= 20:
            result['recommendation'] = 'Low Risk - Be Cautious'
        else:
            result['recommendation'] = 'Likely Safe'
        
        return result
    
    def analyze_email(self, subject: str, body: str, sender: str = "") -> Dict[str, Any]:
        """Analyze email content for scam/fraud."""
        combined_text = f"Subject: {subject}\n\n{body}"
        
        result = self.analyze_text(combined_text)
        result['email_analysis'] = {
            'sender': sender,
            'subject': subject,
            'body_length': len(body)
        }
        
        # Additional email-specific checks
        if sender:
            # Check for spoofed sender patterns
            spoof_patterns = [
                r'noreply@.*\.tk$',
                r'.*@.*\.ml$',
                r'security@.*\.(?!com|org|net)',
                r'.*paypal.*@.*\.(?!paypal\.com)',
                r'.*amazon.*@.*\.(?!amazon\.com)',
            ]
            
            for pattern in spoof_patterns:
                if re.search(pattern, sender, re.IGNORECASE):
                    result['risk_score'] = min(result['risk_score'] + 20, 100)
                    result['suspicious_keywords'].append(f'SPOOFED SENDER: {sender}')
                    break
        
        return result


# Singleton instance
_scam_detector = None

def get_scam_detector() -> ScamDetectionService:
    """Get or create the scam detection service instance."""
    global _scam_detector
    if _scam_detector is None:
        _scam_detector = ScamDetectionService()
    return _scam_detector

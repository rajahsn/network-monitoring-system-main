from flask import Blueprint, jsonify, render_template, request
from werkzeug.utils import secure_filename

from app.services.security_scanner import get_scam_detector
from app.services.pdf_scanner import get_pdf_scanner
from app.utils.auth import login_required, role_required

scanner_bp = Blueprint("scanner", __name__)


ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@scanner_bp.get("/security-scanner")
@login_required
def security_scanner_page():
    """Render the security scanner page."""
    pdf_scanner = get_pdf_scanner()
    sample_safe = pdf_scanner.get_sample_safe_pdfs_info()
    sample_unsafe = pdf_scanner.get_sample_unsafe_pdfs_info()
    
    return render_template(
        "security_scanner.html",
        sample_safe_pdfs=sample_safe,
        sample_unsafe_pdfs=sample_unsafe
    )


@scanner_bp.post("/api/analyze-text")
@login_required
def analyze_text():
    """API endpoint to analyze text for scam/fraud."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    
    if not text:
        return jsonify({"error": "Text is required"}), 400
    
    if len(text) > 10000:
        return jsonify({"error": "Text exceeds maximum length of 10000 characters"}), 400
    
    detector = get_scam_detector()
    result = detector.analyze_text(text)
    
    return jsonify({
        "success": True,
        "analysis": result
    })


@scanner_bp.post("/api/analyze-url")
@login_required
def analyze_url():
    """API endpoint to analyze a URL for suspicious characteristics."""
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()
    
    if not url:
        return jsonify({"error": "URL is required"}), 400
    
    detector = get_scam_detector()
    result = detector.analyze_url(url)
    
    return jsonify({
        "success": True,
        "analysis": result
    })


@scanner_bp.post("/api/analyze-email")
@login_required
def analyze_email():
    """API endpoint to analyze email content for scam/fraud."""
    data = request.get_json(silent=True) or {}
    subject = data.get("subject", "").strip()
    body = data.get("body", "").strip()
    sender = data.get("sender", "").strip()
    
    if not subject and not body:
        return jsonify({"error": "Subject or body is required"}), 400
    
    if len(subject) > 500 or len(body) > 10000:
        return jsonify({"error": "Content exceeds maximum length"}), 400
    
    detector = get_scam_detector()
    result = detector.analyze_email(subject, body, sender)
    
    return jsonify({
        "success": True,
        "analysis": result
    })


@scanner_bp.post("/api/scan-pdf")
@login_required
@role_required("admin", "security_analyst")
def scan_pdf():
    """API endpoint to scan a PDF file for security threats."""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400
    
    filename = secure_filename(file.filename)
    
    try:
        file_content = file.read()
        
        # Check file size (max 10MB)
        if len(file_content) > 10 * 1024 * 1024:
            return jsonify({"error": "File size exceeds 10MB limit"}), 400
        
        scanner = get_pdf_scanner()
        result = scanner.scan_pdf(file_content, filename)
        
        return jsonify({
            "success": True,
            "scan_result": result.to_dict()
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to scan PDF: {str(e)}"}), 500


@scanner_bp.get("/api/sample-pdfs")
@login_required
def get_sample_pdfs_info():
    """API endpoint to get information about sample PDFs."""
    scanner = get_pdf_scanner()
    
    return jsonify({
        "success": True,
        "safe_samples": scanner.get_sample_safe_pdfs_info(),
        "unsafe_samples": scanner.get_sample_unsafe_pdfs_info()
    })


@scanner_bp.post("/api/batch-analyze-urls")
@login_required
@role_required("admin", "security_analyst")
def batch_analyze_urls():
    """API endpoint to batch analyze multiple URLs."""
    data = request.get_json(silent=True) or {}
    urls = data.get("urls", [])
    
    if not urls or not isinstance(urls, list):
        return jsonify({"error": "URLs array is required"}), 400
    
    if len(urls) > 50:
        return jsonify({"error": "Maximum 50 URLs allowed per batch"}), 400
    
    detector = get_scam_detector()
    results = []
    
    for url in urls:
        if url.strip():
            result = detector.analyze_url(url.strip())
            results.append(result)
    
    # Calculate summary
    suspicious_count = sum(1 for r in results if r['is_suspicious'])
    high_risk_count = sum(1 for r in results if r['risk_score'] >= 70)
    
    return jsonify({
        "success": True,
        "summary": {
            "total": len(results),
            "suspicious": suspicious_count,
            "high_risk": high_risk_count,
            "safe": len(results) - suspicious_count
        },
        "results": results
    })


@scanner_bp.get("/api/threat-intel-feed")
@login_required
@role_required("admin", "security_analyst")
def threat_intel_feed():
    """API endpoint providing threat intelligence for common scam patterns."""
    detector = get_scam_detector()
    
    return jsonify({
        "success": True,
        "threat_intel": {
            "suspicious_keywords": detector.SUSPICIOUS_KEYWORDS,
            "suspicious_url_patterns": detector.SUSPICIOUS_URL_PATTERNS,
            "phishing_indicators": detector.PHISHING_INDICATORS,
            "dangerous_tlds": ['.tk', '.ml', '.ga', '.cf', '.xyz', '.top', '.club'],
            "common_spoofed_domains": [
                "paypal", "amazon", "apple", "microsoft", 
                "google", "facebook", "netflix", "bankofamerica",
                "chase", "wellsfargo", "irs", "usps"
            ]
        }
    })

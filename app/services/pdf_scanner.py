import re
import io
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

import PyPDF2
from PyPDF2.errors import PdfReadError

from app.services.security_scanner import get_scam_detector


@dataclass
class PDFAnalysisResult:
    """Data class for PDF analysis results."""
    filename: str
    is_safe: bool
    risk_score: int
    file_size: int
    page_count: int
    
    # Security indicators
    has_javascript: bool
    has_embedded_files: bool
    has_external_links: bool
    has_form_fields: bool
    has_encrypted_content: bool
    
    # Content analysis
    extracted_text: str
    suspicious_urls: List[Dict[str, Any]]
    suspicious_content: List[str]
    
    # Metadata
    metadata: Dict[str, str]
    
    # Final verdict
    verdict: str
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return asdict(self)


class PDFScannerService:
    """Service for scanning PDF files for security threats."""
    
    # Suspicious patterns in PDFs
    MALICIOUS_PDF_PATTERNS = [
        r'/JavaScript',  # JavaScript in PDF
        r'/JS',  # JavaScript shorthand
        r'/OpenAction',  # Automatic action on open
        r'/Launch',  # Launch action
        r'/AA',  # Additional actions
        r'/AcroForm',  # Form with potential scripts
        r'/XFA',  # XML Forms Architecture
        r'/EmbeddedFile',  # Embedded files
        r'/ObjectStream',  # Object streams (can hide content)
        r'/JBIG2Decode',  # JBIG2 decoder vulnerabilities
        r'/FlateDecode.*?(?=/).*?/Type\s*/Action',  # Compressed actions
    ]
    
    # Suspicious keywords in PDF content
    SUSPICIOUS_KEYWORDS = [
        'javascript', 'js', 'eval', 'function', 'alert', 'document.write',
        'xmlhttprequest', 'fetch', 'curl', 'wget', 'powershell',
        'cmd.exe', 'command.com', 'system32', 'regsvr32', 'mshta',
        'createobject', 'shell', 'run', 'execute', 'exec',
        'unescape', 'fromcharcode', 'string.fromcharcode',
        'activex', 'vbscript', 'jscript', 'wscript',
        'download', 'install', 'update', 'patch', 'crack',
        'password', 'login', 'credential', 'ssn', 'credit card',
        'wire transfer', 'urgent', 'immediate action', 'click here'
    ]
    
    # File extensions that are suspicious when embedded in PDFs
    DANGEROUS_EXTENSIONS = [
        '.exe', '.dll', '.bat', '.cmd', '.sh', '.php',
        '.vbs', '.js', '.wsf', '.hta', '.ps1', '.scr',
        '.com', '.pif', '.jar', '.py', '.rb', '.pl'
    ]
    
    def __init__(self):
        self.scam_detector = get_scam_detector()
    
    def scan_pdf(self, file_content: bytes, filename: str = "unknown.pdf") -> PDFAnalysisResult:
        """Scan a PDF file for security threats."""
        result = PDFAnalysisResult(
            filename=filename,
            is_safe=True,
            risk_score=0,
            file_size=len(file_content),
            page_count=0,
            has_javascript=False,
            has_embedded_files=False,
            has_external_links=False,
            has_form_fields=False,
            has_encrypted_content=False,
            extracted_text="",
            suspicious_urls=[],
            suspicious_content=[],
            metadata={},
            verdict="Safe",
            recommendations=[]
        )
        
        try:
            pdf_file = io.BytesIO(file_content)
            reader = PyPDF2.PdfReader(pdf_file)
            
            # Basic file info
            result.page_count = len(reader.pages)
            
            # Check if encrypted
            if reader.is_encrypted:
                result.has_encrypted_content = True
                result.risk_score += 10
                result.suspicious_content.append("PDF is password protected/encrypted")
                result.recommendations.append("Encrypted PDFs may hide malicious content")
            
            # Extract metadata
            try:
                if reader.metadata:
                    for key, value in reader.metadata.items():
                        if value:
                            clean_key = key.replace('/', '') if isinstance(key, str) else str(key)
                            result.metadata[clean_key] = str(value)
            except:
                pass
            
            # Check for form fields (AcroForm)
            try:
                if '/AcroForm' in reader.trailer['/Root']:
                    result.has_form_fields = True
                    result.risk_score += 15
                    result.suspicious_content.append("Contains interactive form fields")
                    result.recommendations.append("PDF forms may contain malicious scripts")
            except:
                pass
            
            # Extract text from all pages
            extracted_text_parts = []
            for page_num, page in enumerate(reader.pages):
                try:
                    text = page.extract_text() or ""
                    extracted_text_parts.append(text)
                except:
                    pass
            
            result.extracted_text = "\n".join(extracted_text_parts)
            
            # Analyze extracted text with scam detector
            if result.extracted_text:
                text_analysis = self.scam_detector.analyze_text(result.extracted_text)
                
                if text_analysis['is_spam']:
                    result.risk_score += 20
                    result.suspicious_content.append(f"Suspicious text content detected (confidence: {text_analysis['confidence']}%)")
                
                # Add suspicious URLs found in text
                for url_analysis in text_analysis['url_analysis']:
                    if url_analysis['is_suspicious']:
                        result.suspicious_urls.append(url_analysis)
                        result.risk_score += url_analysis['risk_score'] // 3
                
                if text_analysis['suspicious_keywords']:
                    for keyword in text_analysis['suspicious_keywords'][:5]:  # Limit to top 5
                        if keyword not in result.suspicious_content:
                            result.suspicious_content.append(f"Keyword: {keyword}")
            
            # Check for suspicious patterns in raw PDF structure
            try:
                pdf_file.seek(0)
                raw_content = pdf_file.read().decode('latin-1', errors='ignore')
                
                # Check for JavaScript patterns
                for pattern in self.MALICIOUS_PDF_PATTERNS[:6]:  # JavaScript related
                    if re.search(pattern, raw_content, re.IGNORECASE):
                        result.has_javascript = True
                        result.risk_score += 25
                        result.suspicious_content.append(f"Contains JavaScript code pattern: {pattern}")
                        result.recommendations.append("PDFs with JavaScript can execute malicious code")
                        break
                
                # Check for embedded files
                if re.search(r'/EmbeddedFile|/Filespec', raw_content, re.IGNORECASE):
                    result.has_embedded_files = True
                    result.risk_score += 20
                    result.suspicious_content.append("Contains embedded files")
                    result.recommendations.append("Embedded files may contain malware")
                    
                    # Check for dangerous file extensions in embedded files
                    for ext in self.DANGEROUS_EXTENSIONS:
                        if ext.encode() in file_content or ext in raw_content:
                            result.risk_score += 30
                            result.suspicious_content.append(f"Potentially dangerous embedded file: {ext}")
                            result.recommendations.append(f"Contains {ext} file - high risk")
                
                # Check for launch actions
                if re.search(r'/Launch|/Win', raw_content, re.IGNORECASE):
                    result.risk_score += 35
                    result.suspicious_content.append("Contains executable launch actions")
                    result.recommendations.append("Launch actions can execute system commands - DANGEROUS")
                
                # Check for external references (URI)
                if re.search(r'/URI\s*\(|http[s]?://', raw_content, re.IGNORECASE):
                    result.has_external_links = True
                    if not result.suspicious_urls:  # Only add if not already found
                        result.risk_score += 10
                        result.suspicious_content.append("Contains external links/URLs")
                
                # Check for suspicious keywords in raw content
                raw_lower = raw_content.lower()
                keyword_count = 0
                for keyword in self.SUSPICIOUS_KEYWORDS:
                    if keyword in raw_lower:
                        keyword_count += 1
                        if keyword_count <= 3:  # Limit entries
                            result.suspicious_content.append(f"Suspicious keyword found: {keyword}")
                
                if keyword_count > 0:
                    result.risk_score += min(keyword_count * 5, 25)
                
            except Exception as e:
                result.suspicious_content.append(f"Error analyzing PDF structure: {str(e)}")
            
            # Determine final verdict
            result.risk_score = min(result.risk_score, 100)
            
            if result.risk_score >= 70:
                result.is_safe = False
                result.verdict = "DANGEROUS - Do Not Open"
                result.recommendations.insert(0, "⚠️ HIGH RISK: This PDF contains potentially malicious features")
            elif result.risk_score >= 40:
                result.is_safe = False
                result.verdict = "Suspicious - Proceed with Caution"
                result.recommendations.insert(0, "⚠️ MEDIUM RISK: Verify source before opening")
            elif result.risk_score >= 20:
                result.verdict = "Low Risk - Verify Source"
                if not result.recommendations:
                    result.recommendations.append("Verify the sender before opening")
            else:
                result.verdict = "Safe - No Threats Detected"
                result.recommendations.append("No suspicious content detected")
            
            return result
            
        except PdfReadError as e:
            result.is_safe = False
            result.risk_score = 50
            result.verdict = "Error - Cannot Read PDF"
            result.suspicious_content.append(f"PDF read error: {str(e)}")
            result.recommendations.append("File may be corrupted or password protected")
            return result
            
        except Exception as e:
            result.is_safe = False
            result.risk_score = 30
            result.verdict = "Error - Analysis Failed"
            result.suspicious_content.append(f"Analysis error: {str(e)}")
            result.recommendations.append("Unable to fully analyze this PDF")
            return result
    
    def get_sample_safe_pdfs_info(self) -> List[Dict[str, Any]]:
        """Return information about sample safe PDFs for demonstration."""
        return [
            {
                "name": "business_report_safe.pdf",
                "description": "Annual business report with charts and financial data",
                "features": [
                    "No JavaScript",
                    "No embedded files",
                    "Clean text content",
                    "Standard metadata"
                ],
                "expected_verdict": "Safe"
            },
            {
                "name": "resume_sample_safe.pdf",
                "description": "Professional resume/CV document",
                "features": [
                    "Simple text content",
                    "No external links",
                    "No interactive elements",
                    "Standard formatting"
                ],
                "expected_verdict": "Safe"
            },
            {
                "name": "research_paper_safe.pdf",
                "description": "Academic research paper with citations",
                "features": [
                    "Educational content",
                    "No suspicious patterns",
                    "Standard PDF structure",
                    "Legitimate citations"
                ],
                "expected_verdict": "Safe"
            }
        ]
    
    def get_sample_unsafe_pdfs_info(self) -> List[Dict[str, Any]]:
        """Return information about sample unsafe PDFs for demonstration."""
        return [
            {
                "name": "invoice_malware.pdf",
                "description": "Fake invoice with embedded JavaScript malware",
                "threats": [
                    "JavaScript code that executes on open",
                    "Attempts to download additional malware",
                    "Spoofed sender claiming to be from accounting department"
                ],
                "risk_level": "HIGH",
                "expected_verdict": "DANGEROUS"
            },
            {
                "name": "phishing_form.pdf",
                "description": "PDF form designed to steal credentials",
                "threats": [
                    "AcroForm with data collection fields",
                    "Submits data to suspicious external URL",
                    "Masquerades as bank login form"
                ],
                "risk_level": "HIGH",
                "expected_verdict": "DANGEROUS"
            },
            {
                "name": "resume_suspicious.pdf",
                "description": "Resume with hidden embedded executable",
                "threats": [
                    "Contains embedded .exe file",
                    "Social engineering - claims to be job applicant",
                    "Hidden payload in attachment"
                ],
                "risk_level": "CRITICAL",
                "expected_verdict": "DANGEROUS"
            },
            {
                "name": "urgent_notice.pdf",
                "description": "Fake urgent notice with scam content",
                "threats": [
                    "Social engineering - urgent language",
                    "Requests wire transfer",
                    "Contains suspicious external links"
                ],
                "risk_level": "MEDIUM",
                "expected_verdict": "Suspicious"
            }
        ]


# Singleton instance
_pdf_scanner = None

def get_pdf_scanner() -> PDFScannerService:
    """Get or create the PDF scanner service instance."""
    global _pdf_scanner
    if _pdf_scanner is None:
        _pdf_scanner = PDFScannerService()
    return _pdf_scanner

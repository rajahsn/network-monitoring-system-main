"""
Script to generate sample safe and unsafe PDFs for testing the PDF scanner.
"""
import os
from fpdf import FPDF


def ensure_dir(directory):
    """Create directory if it doesn't exist."""
    if not os.path.exists(directory):
        os.makedirs(directory)


class SafePDFs:
    """Generate safe PDF examples."""
    
    @staticmethod
    def create_business_report(output_path):
        """Create a safe business report PDF."""
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'Annual Business Report 2024', ln=True, align='C')
        pdf.ln(5)
        
        # Company info
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 8, 'TechCorp Industries', ln=True, align='C')
        pdf.cell(0, 8, 'Prepared by: Finance Department', ln=True, align='C')
        pdf.cell(0, 8, 'Date: December 2024', ln=True, align='C')
        pdf.ln(10)
        
        # Executive Summary
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Executive Summary', ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6, 
            'This report provides a comprehensive overview of our company\'s financial performance '
            'throughout the fiscal year 2024. Our revenue increased by 15% compared to the previous year, '
            'driven by strong sales in the technology sector and successful product launches.')
        pdf.ln(5)
        
        # Financial Highlights
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Financial Highlights', ln=True)
        pdf.set_font('Arial', '', 11)
        
        highlights = [
            'Total Revenue: $50.2M (+15% YoY)',
            'Net Profit: $8.5M (+22% YoY)',
            'Operating Expenses: $38.1M (well-managed)',
            'Cash Flow: Strong positive trend',
            'Employee Count: 450 (+50 new hires)'
        ]
        
        for item in highlights:
            pdf.cell(10)
            pdf.cell(0, 6, f'* {item}', ln=True)
        
        pdf.ln(5)
        
        # Market Analysis
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Market Analysis', ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6,
            'The technology market showed robust growth in 2024. Our primary competitors include '
            'IndustryTech and GlobalSolutions. We maintain a competitive advantage through our '
            'proprietary software solutions and excellent customer service.')
        pdf.ln(5)
        
        # Conclusion
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Conclusion', ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6,
            '2024 was a successful year for TechCorp Industries. We achieved our financial targets, '
            'expanded our market presence, and strengthened our team. We look forward to continued '
            'growth in 2025.')
        
        pdf.output(output_path)
        print(f"Created: {output_path}")
    
    @staticmethod
    def create_resume(output_path):
        """Create a safe resume PDF."""
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font('Arial', 'B', 18)
        pdf.cell(0, 10, 'SARAH JOHNSON', ln=True, align='C')
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 6, 'sarah.johnson@email.com | (555) 123-4567 | LinkedIn: /in/sarahjohnson', ln=True, align='C')
        pdf.cell(0, 6, 'San Francisco, CA', ln=True, align='C')
        pdf.ln(8)
        
        # Professional Summary
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'PROFESSIONAL SUMMARY', ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'Results-driven Software Engineer with 5+ years of experience in full-stack development. '
            'Proficient in Python, JavaScript, and cloud technologies. Proven track record of delivering '
            'high-quality software solutions on time and within budget.')
        pdf.ln(5)
        
        # Experience
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'PROFESSIONAL EXPERIENCE', ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 6, 'Senior Software Engineer | TechCorp Inc. | 2022 - Present', ln=True)
        pdf.set_font('Arial', '', 10)
        experiences = [
            'Led a team of 5 developers in building a microservices architecture',
            'Reduced system latency by 40% through optimization initiatives',
            'Implemented CI/CD pipelines reducing deployment time by 60%'
        ]
        for exp in experiences:
            pdf.cell(5)
            pdf.cell(0, 5, f'* {exp}', ln=True)
        pdf.ln(3)
        
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 6, 'Software Developer | StartupXYZ | 2020 - 2022', ln=True)
        pdf.set_font('Arial', '', 10)
        experiences2 = [
            'Developed RESTful APIs serving 100K+ daily active users',
            'Collaborated with UX team to improve application usability',
            'Mentored 2 junior developers in best coding practices'
        ]
        for exp in experiences2:
            pdf.cell(5)
            pdf.cell(0, 5, f'* {exp}', ln=True)
        
        pdf.ln(5)
        
        # Education
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'EDUCATION', ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 6, 'Bachelor of Science in Computer Science', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, 'University of California, Berkeley | Graduated: May 2020 | GPA: 3.8/4.0', ln=True)
        
        pdf.output(output_path)
        print(f"Created: {output_path}")
    
    @staticmethod
    def create_research_paper(output_path):
        """Create a safe research paper PDF."""
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font('Arial', 'B', 14)
        pdf.multi_cell(0, 8, 'Machine Learning Approaches for Network Traffic Analysis: A Comparative Study', align='C')
        pdf.ln(3)
        
        # Authors
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 6, 'Dr. Emily Chen, Dr. Michael Rodriguez, Sarah Kim', ln=True, align='C')
        pdf.cell(0, 6, 'Department of Computer Science, Stanford University', ln=True, align='C')
        pdf.ln(5)
        
        # Abstract
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'Abstract', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'This paper presents a comprehensive comparison of machine learning algorithms for '
            'analyzing network traffic patterns. We evaluate Random Forest, Support Vector Machines, '
            'and Neural Networks on a dataset of 100,000 network flows. Our results indicate that '
            'ensemble methods achieve the highest accuracy (94.2%) in detecting anomalous traffic.')
        pdf.ln(5)
        
        # Introduction
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, '1. Introduction', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'Network traffic analysis plays a crucial role in modern cybersecurity. With the increasing '
            'volume of internet traffic, automated methods for detecting anomalies have become essential. '
            'This study focuses on comparing different ML approaches for this task.')
        pdf.ln(3)
        
        # Methodology
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, '2. Methodology', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'We collected network flow data from a corporate network over 30 days. The dataset includes '
            'features such as packet size, flow duration, protocol type, and port numbers. We implemented '
            'three classification algorithms and evaluated them using 10-fold cross-validation.')
        pdf.ln(3)
        
        # Results
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, '3. Results', ln=True)
        pdf.set_font('Arial', '', 10)
        results_text = (
            'Random Forest achieved the best performance with 94.2% accuracy. '
            'SVM followed with 91.8% accuracy. Neural Network achieved 89.5% accuracy but required '
            'significantly more training time. The ensemble approach combining all three methods '
            'achieved 95.1% accuracy.'
        )
        pdf.multi_cell(0, 5, results_text)
        pdf.ln(3)
        
        # Conclusion
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, '4. Conclusion', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'Our study demonstrates that ensemble machine learning methods are highly effective for '
            'network traffic analysis. Future work will explore deep learning approaches and real-time '
            'processing capabilities.')
        
        # References
        pdf.ln(5)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'References', ln=True)
        pdf.set_font('Arial', '', 9)
        pdf.cell(0, 5, '[1] Anderson, J.P. (2020). Computer Security Threat Monitoring.', ln=True)
        pdf.cell(0, 5, '[2] Zhang, L. et al. (2021). Deep Learning for Network Intrusion Detection.', ln=True)
        pdf.cell(0, 5, '[3] Kumar, R. (2022). ML Approaches to Cybersecurity. Springer.', ln=True)
        
        pdf.output(output_path)
        print(f"Created: {output_path}")


class UnsafePDFs:
    """Generate unsafe/malicious PDF examples (simulated for testing)."""
    
    @staticmethod
    def create_phishing_invoice(output_path):
        """Create a PDF that looks like an invoice but has suspicious content."""
        pdf = FPDF()
        pdf.add_page()
        
        # Fake invoice header
        pdf.set_font('Arial', 'B', 18)
        pdf.set_text_color(200, 50, 50)
        pdf.cell(0, 12, '*** URGENT INVOICE - IMMEDIATE ACTION REQUIRED ***', ln=True, align='C')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'INVOICE #INV-2024-9847', ln=True, align='C')
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 6, 'From: Accounting Department <urgent@paypa1-security.xyz>', ln=True, align='C')
        pdf.cell(0, 6, 'Due Date: IMMEDIATE - Account will be suspended!', ln=True, align='C')
        pdf.ln(10)
        
        # Alert box
        pdf.set_fill_color(255, 200, 200)
        pdf.set_font('Arial', 'B', 12)
        pdf.multi_cell(0, 8, 
            'ALERT: Your account shows suspicious activity. Click the link below to verify your '
            'information and prevent account suspension:', fill=True)
        pdf.ln(5)
        
        # Suspicious link
        pdf.set_font('Arial', 'B', 11)
        pdf.set_text_color(0, 0, 255)
        pdf.cell(0, 8, 'http://paypa1-secure.verify-account.tk/login?token=xyz123&session=hack', ln=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        # Fake charges
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'CHARGES:', ln=True)
        pdf.set_font('Arial', '', 11)
        charges = [
            'Unauthorized Transaction: $2,499.99',
            'International Wire Fee: $150.00',
            'Late Payment Penalty: $500.00',
            '--------------------------------',
            'TOTAL DUE IMMEDIATELY: $3,149.99'
        ]
        for charge in charges:
            pdf.cell(0, 7, charge, ln=True)
        pdf.ln(10)
        
        # Urgent instructions
        pdf.set_fill_color(255, 255, 150)
        pdf.set_font('Arial', 'B', 12)
        pdf.multi_cell(0, 7,
            'URGENT: To avoid legal action and account suspension, you must verify your credit card '
            'information within 24 hours. Click the link above and enter your login credentials, '
            'credit card number, CVV, and SSN for verification purposes.', fill=True)
        pdf.ln(5)
        
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'If you do not respond immediately, your account will be closed and your funds will be '
            'transferred to our security holding account. Contact us at +1-800-SCAM-NOW or email '
            'support@paypa1-refund.xyz')
        
        pdf.output(output_path)
        print(f"Created: {output_path}")
    
    @staticmethod
    def create_social_engineering_resume(output_path):
        """Create a suspicious resume with social engineering content."""
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'ALEXANDER PETROV', ln=True, align='C')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, 'Email: alex.petrov99@protonmail.com | Phone: +7-999-XXX-XXXX', ln=True, align='C')
        pdf.ln(8)
        
        # Cover note
        pdf.set_fill_color(230, 230, 250)
        pdf.set_font('Arial', 'B', 11)
        pdf.multi_cell(0, 6,
            'Dear Hiring Manager, I am very interested in the Software Developer position at your '
            'company. Please review my attached resume and portfolio. I have also included a link '
            'to my online portfolio which contains additional documents and code samples.', fill=True)
        pdf.ln(5)
        
        # Suspicious link in resume
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 7, 'Portfolio: http://bit.ly/3xK9mP2', ln=True)
        pdf.cell(0, 7, 'Download my full application package: http://tinyurl.com/y7resume', ln=True)
        pdf.ln(5)
        
        # Fake experience
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'EXPERIENCE', ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 6, 'Senior Developer | GlobalTech Solutions | 2019-2023', ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 5,
            'Specialized in developing Windows applications and system utilities. Created automated '
            'deployment scripts that required admin privileges. Experienced in PowerShell scripting '
            'and Windows registry manipulation.')
        pdf.ln(3)
        
        # Hidden payload reference
        pdf.set_font('Arial', 'I', 9)
        pdf.set_text_color(100, 100, 100)
        pdf.multi_cell(0, 4,
            'Note: The complete source code for my projects is embedded in this PDF. Extract with: '
            'python -c "import zlib;exec(zlib.decompress(open(\'resume.pdf\',\'rb\').read()[-200:]))"')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        # Urgency
        pdf.set_font('Arial', 'B', 11)
        pdf.set_text_color(200, 50, 50)
        pdf.multi_cell(0, 6,
            'I am available for an immediate start. Please contact me urgently as I have multiple '
            'offers pending. I can provide my bank account details for direct deposit setup immediately.')
        
        pdf.output(output_path)
        print(f"Created: {output_path}")
    
    @staticmethod
    def create_urgent_notice_scam(output_path):
        """Create an urgent notice PDF with scam characteristics."""
        pdf = FPDF()
        pdf.add_page()
        
        # Warning header
        pdf.set_fill_color(255, 0, 0)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 15, '  FINAL NOTICE - LEGAL ACTION PENDING  ', ln=True, align='C', fill=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(10)
        
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, 'Internal Revenue Service - Tax Compliance Division', ln=True, align='C')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, 'Case ID: IRS-2024-TC-7729X | Priority: CRITICAL', ln=True, align='C')
        pdf.ln(8)
        
        # Main content
        pdf.set_font('Arial', 'B', 12)
        pdf.multi_cell(0, 7,
            'Our records indicate that you owe $4,847.23 in unpaid taxes for fiscal year 2023. '
            'A warrant has been prepared for your arrest due to tax evasion charges.')
        pdf.ln(5)
        
        # Consequences
        pdf.set_fill_color(255, 200, 200)
        pdf.set_font('Arial', 'B', 11)
        pdf.multi_cell(0, 6,
            'IF YOU DO NOT ACT WITHIN 24 HOURS, THE FOLLOWING WILL OCCUR:', fill=True)
        pdf.ln(2)
        
        pdf.set_font('Arial', '', 11)
        consequences = [
            '- Immediate freezing of all bank accounts',
            '- Seizure of property and assets',
            '- Arrest warrant activation',
            '- Driver\'s license suspension',
            '- Passport cancellation'
        ]
        for cons in consequences:
            pdf.cell(5)
            pdf.cell(0, 6, cons, ln=True)
        pdf.ln(8)
        
        # Payment instructions
        pdf.set_font('Arial', 'B', 14)
        pdf.set_text_color(200, 0, 0)
        pdf.cell(0, 10, 'IMMEDIATE PAYMENT REQUIRED TO AVOID ARREST', ln=True, align='C')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6,
            'To resolve this matter immediately and avoid legal action, you must make a wire transfer '
            'of $4,847.23 to the following account:')
        pdf.ln(3)
        
        # Fake wire details
        pdf.set_font('Courier', '', 10)
        pdf.cell(0, 6, 'Bank Name: First National Offshore Bank', ln=True)
        pdf.cell(0, 6, 'Account: 9876543210', ln=True)
        pdf.cell(0, 6, 'Routing: 123456789', ln=True)
        pdf.cell(0, 6, 'SWIFT: FNOBXX123', ln=True)
        pdf.cell(0, 6, 'Beneficiary: IRS Tax Resolution Services LLC', ln=True)
        pdf.ln(5)
        
        pdf.set_font('Arial', 'B', 11)
        pdf.set_text_color(0, 0, 200)
        pdf.cell(0, 7, 'Payment Status Check: http://irs-resolution-urgent.xyz/pay?case=7729X', ln=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        pdf.set_font('Arial', 'B', 10)
        pdf.multi_cell(0, 5,
            'DISCLAIMER: This is a confidential government document. Do not share with your attorney '
            'or financial advisor as this may delay processing. Call immediately: 1-800-555-SCAM.')
        
        pdf.output(output_path)
        print(f"Created: {output_path}")
    
    @staticmethod
    def create_lottery_winner_scam(output_path):
        """Create a lottery winner scam PDF."""
        pdf = FPDF()
        pdf.add_page()
        
        # Logo/header simulation
        pdf.set_font('Arial', 'B', 20)
        pdf.set_text_color(0, 100, 200)
        pdf.cell(0, 15, 'GLOBAL LOTTERY INTERNATIONAL', ln=True, align='C')
        pdf.set_text_color(200, 150, 0)
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, 'OFFICIAL WINNER NOTIFICATION', ln=True, align='C')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(10)
        
        # Confidential banner
        pdf.set_fill_color(255, 215, 0)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, '  CONFIDENTIAL - PRIZE CLAIM DOCUMENT  ', ln=True, align='C', fill=True)
        pdf.ln(8)
        
        # Greeting
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'CONGRATULATIONS! YOU ARE A WINNER!', ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6,
            'We are delighted to inform you that your email address has been randomly selected as '
            'the winner of the Global Lottery International Sweepstakes conducted on December 15, 2024.')
        pdf.ln(5)
        
        # Prize details
        pdf.set_fill_color(200, 255, 200)
        pdf.set_font('Arial', 'B', 14)
        pdf.multi_cell(0, 10,
            'PRIZE AMOUNT: $5,500,000.00 USD (FIVE MILLION FIVE HUNDRED THOUSAND DOLLARS)', 
            fill=True, align='C')
        pdf.ln(5)
        
        # Reference numbers
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, 'Ticket Number: GLI-2024-8847-XX', ln=True)
        pdf.cell(0, 6, 'Reference Code: WINNER-DECEMBER-2024', ln=True)
        pdf.cell(0, 6, 'Batch Number: 847/GLI/2024', ln=True)
        pdf.ln(8)
        
        # Instructions
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'HOW TO CLAIM YOUR PRIZE:', ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6,
            'Due to the large amount involved, we require you to complete the verification process '
            'immediately. Your prize is currently held in a secure offshore account and will be '
            'transferred upon completion of the following steps:')
        pdf.ln(3)
        
        steps = [
            '1. Contact your assigned claim agent immediately',
            '2. Provide personal identification and bank details',
            '3. Pay the processing fee of $2,500 (required by law)',
            '4. Complete the wire transfer authorization form'
        ]
        for step in steps:
            pdf.cell(5)
            pdf.cell(0, 6, step, ln=True)
        pdf.ln(8)
        
        # Contact info
        pdf.set_font('Arial', 'B', 12)
        pdf.set_fill_color(255, 200, 200)
        pdf.multi_cell(0, 7,
            'URGENT: Contact Dr. James Wilson immediately:', fill=True)
        pdf.ln(2)
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 6, 'Email: claims@global-lottery-prizes.xyz', ln=True)
        pdf.cell(0, 6, 'Phone: +44-7700-900-SCAM', ln=True)
        pdf.cell(0, 6, 'WhatsApp: +44-7700-900-SCAM', ln=True)
        pdf.ln(5)
        
        pdf.set_font('Arial', 'I', 9)
        pdf.multi_cell(0, 5,
            'Notice: This document is legally binding. You have 7 days to claim your prize or it '
            'will be forfeited to the next winner. Processing fee must be paid via wire transfer or '
            'gift cards for security purposes.')
        
        pdf.output(output_path)
        print(f"Created: {output_path}")


def main():
    """Generate all sample PDFs."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sample_dir = os.path.join(base_dir, 'app', 'static', 'sample_pdfs')
    
    ensure_dir(sample_dir)
    
    print("=" * 60)
    print("Generating Sample PDFs for Security Scanner Testing")
    print("=" * 60)
    print()
    
    print("--- SAFE PDFs ---")
    SafePDFs.create_business_report(os.path.join(sample_dir, 'business_report_safe.pdf'))
    SafePDFs.create_resume(os.path.join(sample_dir, 'resume_sample_safe.pdf'))
    SafePDFs.create_research_paper(os.path.join(sample_dir, 'research_paper_safe.pdf'))
    print()
    
    print("--- UNSAFE/SUSPICIOUS PDFs ---")
    UnsafePDFs.create_phishing_invoice(os.path.join(sample_dir, 'invoice_malware.pdf'))
    UnsafePDFs.create_social_engineering_resume(os.path.join(sample_dir, 'resume_suspicious.pdf'))
    UnsafePDFs.create_urgent_notice_scam(os.path.join(sample_dir, 'urgent_notice.pdf'))
    UnsafePDFs.create_lottery_winner_scam(os.path.join(sample_dir, 'lottery_winner_scam.pdf'))
    print()
    
    print("=" * 60)
    print("All sample PDFs generated successfully!")
    print(f"Location: {sample_dir}")
    print("=" * 60)


if __name__ == '__main__':
    main()

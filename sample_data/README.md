# Sample Data for Phishing Detection System

This folder contains sample data files for testing all the security analysis tools in the Phishing Detection System.

## File Structure

### URL Scanner
- **url_scanner_safe.json** - 15 legitimate/safe URLs
- **url_scanner_malware.json** - 15 malicious/phishing URLs

### File Analyzer
- **file_analyzer_safe.json** - 15 safe file examples (PDFs, images, documents)
- **file_analyzer_suspicious.json** - 15 suspicious file examples (executables with suspicious names)
- **file_analyzer_phishing.json** - 15 phishing/malware file examples (fake tools, impersonations)

### Network Security Scanner
- **network_security_legitimate.json** - 15 legitimate IP addresses and domains
- **network_security_phishing.json** - 15 phishing/malware IP addresses and domains

### Email Analyzer
- **email_analyzer_safe.json** - 15 legitimate email examples
- **email_analyzer_malware.json** - 15 phishing/malware email examples

### APK Analyzer
- **apk_analyzer_legitimate.json** - 15 legitimate Android app examples
- **apk_analyzer_malware.json** - 15 malware Android app examples

## Usage

These sample data files can be used to:
1. Test the accuracy of detection algorithms
2. Train machine learning models
3. Demonstrate the system's capabilities
4. Validate security analysis features

## Data Format

All files are in JSON format for easy parsing and integration with the application.

## Security Note

⚠️ **WARNING**: The malware/phishing examples are for educational and testing purposes only. Do not use these URLs, files, or domains in production environments or share them publicly without proper security measures.

## Categories

### Safe Data
- Legitimate domains and services
- Trusted file types
- Verified email communications
- Official app stores and developers

### Suspicious Data
- Typosquatting domains
- Files with suspicious naming patterns
- Emails with warning signs
- Apps with excessive permissions

### Malware/Phishing Data
- Known malicious domains
- Executable files with phishing names
- Phishing emails with impersonation
- Malware apps with dangerous permissions


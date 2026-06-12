# Sample Files for File Analyzer

This folder contains sample files in text format that represent different file types for testing the File Analyzer tool.

## File Categories

### Safe Files
- `safe_document.pdf.txt` - Represents a safe PDF document
- `safe_image.jpg.txt` - Represents a safe image file
- `safe_text.txt` - Safe text document
- `safe_archive.zip.txt` - Safe ZIP archive
- `safe_spreadsheet.xlsx.txt` - Safe Excel spreadsheet

### Suspicious Files
- `suspicious_invoice.exe.txt` - Executable with suspicious name
- `suspicious_update.bat.txt` - Suspicious batch script
- `suspicious_receipt.pdf.exe.txt` - Double extension executable
- `suspicious_download.vbs.txt` - Suspicious VBScript
- `suspicious_installer.msi.txt` - Suspicious installer package

### Malware Files
- `malware_paypal_verifier.exe.txt` - PayPal impersonation malware
- `malware_bank_login.exe.txt` - Banking malware
- `malware_amazon_gift.exe.txt` - Fake gift card generator
- `malware_bitcoin_miner.exe.txt` - Cryptocurrency mining malware
- `malware_facebook_hack.exe.txt` - Fake hacking tool
- `malware_netflix_crack.exe.txt` - Fake premium cracker
- `malware_system_cleaner.exe.txt` - Fake system cleaner

## Usage

These files are in `.txt` format but represent different file types. When analyzing:

1. Drag and drop any file into the File Analyzer
2. The system will analyze based on the filename pattern
3. Results will show appropriate risk levels and recommendations

## Note

⚠️ **Important**: These are text representations of files. In a real scenario, actual binary files (.exe, .apk, .dll) would be analyzed. The file analyzer will detect file types based on extensions and content patterns.

## For APK Files

APK files are Android application packages (binary format). To test APK analysis:
- Use actual APK files from trusted sources
- Or create test APK files using Android development tools
- The APK Analyzer tool is designed to analyze actual APK binary files


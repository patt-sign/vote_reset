# Voting Reset Tool

**Reset_glosowania.pyw** is a simple Python application with a graphical user interface (GUI) designed to quickly and effectively clear browser data related to the domain `signphoto.pl`.

## What is it for?

This program deletes local data such as cookies, cache, Local Storage, and IndexedDB that might block re-login and voting on the Signphoto.pl portal. It is especially useful for users facing problems with voting or logging in, who want to avoid manually clearing browser cache.

The tool supports popular Windows browsers:  
- Google Chrome  
- Microsoft Edge  
- Mozilla Firefox  
- Opera  

## How does it work?

- Automatically detects user browser profiles.  
- Deletes only data related to the `signphoto.pl` domain.  
- Displays a completion message and an option to report problems if any occur.  

## Requirements

- Windows operating system  
- Python 3.x with tkinter library (included by default)  

## EXE File and Security

For user convenience, a compiled `.exe` version of the program is available. This executable has been scanned on [VirusTotal](https://www.virustotal.com/gui/file/351bf4c4e260254e8c7dd1ceb497caf0f747fc7c32435543fed56e74c8d902e3/detection) and is free of malware.

### VirusTotal Scan Details:

- **SHA256 Hash**: `351bf4c4e260254e8c7dd1ceb497caf0f747fc7c32435543fed56e74c8d902e3`  
- **Scan Date**: August 3, 2025  
- **Result**: 63 out of 68 antivirus engines did not detect any threat; 5 flagged heuristic suspicions, likely false positives.  

## Installation and Running

1. To use the `.pyw` version, simply run `Reset_glosowania.pyw` with Python (double-click or `python Reset_glosowania.pyw`).  
2. To build your own `.exe` file, use PyInstaller:  

## Contact

If you encounter any issues or have questions, please contact: marekpattgooglemail.com  

---

*Open source project, source code available on GitHub.*

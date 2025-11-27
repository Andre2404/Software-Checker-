## Software Compatibility Checker
A Python tool that automatically checks if your computer meets the system requirements for any software or game by searching and analyzing data from multiple online sources.

## Features
- Automatic System Detection - Scans your computer's hardware specifications
- Multiple Search Methods - Uses various APIs and web scraping techniques
- Smart Compatibility Analysis - Compares your specs with software requirements
- Free API Support - Works with multiple free-tier APIs
- No API Required - Can run with web scraping as fallback method
- Manual Input Option - Enter requirements manually if needed

## Prerequisites
- Python 3.6 or higher
- pip (Python package manager)

Make sure ada file .env nya yang biasa nya berisi 
```
# Google Custom Search API (100 queries/hari GRATIS)
# Cara dapet: https://developers.google.com/custom-search/v1/overview
GOOGLE_API_KEY=your_API_Key
GOOGLE_CX=your_API_Key

# SerpAPI (100 searches/bulan GRATIS)  
# Cara dapet: https://serpapi.com/
SERPAPI_KEY=your_API_Key

# Note: Program tetap bisa jalan TANPA API keys!
# Tapi dengan API keys, hasil akan lebih akurat.
```

## Install required dependencies:
```
pip install psutil requests beautifulsoup4
```

Run the program directly
```
python software_checker.py
```

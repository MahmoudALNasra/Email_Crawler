readme_content = """# 🚀 High-Speed Email Extractor (Google Sheets + Python)

A blazing-fast, multi-threaded Python web scraper built to run entirely within [Google Colab](https://colab.research.google.com/). It reads a list of website URLs from a Google Sheet, concurrently scrapes the homepages for email addresses using advanced Regex, and writes the results directly back to your spreadsheet.

This project was built as a high-performance upgrade from Google Apps Script, solving the classic 6-minute timeout and slow row-by-row execution limits.

## ✨ Features
* **Multi-Threading:** Processes up to 10 websites simultaneously using `concurrent.futures`, drastically reducing total execution time.
* **True "Bulletproof" Resuming:** Pulls all data into memory first to instantly skip already-processed rows, without making redundant API calls.
* **Direct Google Sheets Integration:** Uses `gspread` and Google Colab's native authentication to read and write directly to your live spreadsheet.
* **Batch Updating:** Compiles all scraped emails and updates the Google Sheet in a single, lightning-fast network request.
* **Smart Parsing:** Uses `BeautifulSoup` to parse HTML and robust Regex to identify emails, automatically filtering out common false positives (like image filenames).

## 📋 Prerequisites
1.  A Google Account.
2.  A Google Sheet containing your target URLs.
3.  [Google Colab](https://colab.research.google.com/) (Free tier works perfectly).

## 🚀 Setup & Usage

### 1. Prepare your Google Sheet
Ensure your Google Sheet is formatted to match the script's expectations:
* URLs should be in **Column D** (Index 4).
* The script will output found emails into **Column L** (Index 12).
* Make sure your target tab names match the `SHEET_NAMES` array in the script.

### 2. Configure Google Colab
1. Create a new notebook in Google Colab.
2. Create your **first cell** for authentication and paste the following:

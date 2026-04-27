import requests
import re
from bs4 import BeautifulSoup
import concurrent.futures

# --- CONFIGURATION ---
SPREADSHEET_NAME = "Your Sheet Name here" # <--- Change this!
SHEET_NAMES = [
    'RESTAURANT', 'ELECTRONICS STORE', 'CAR DEALER', 'REAL ESTATE AGENCY', 
    'SUPERMARKET', 'BEAUTY SALON', 'CAFE', 'GYM', 'PHARMACY', 'HOTEL'
]

# Column D is 4, Column L is 12 in 1-based indexing
URL_COL_INDEX = 4 
EMAIL_COL_INDEX = 12

def extract_emails_from_url(url):
    """Scrapes the URL for emails using BeautifulSoup and Regex."""
    if not url or str(url).strip() == '' or str(url).strip().lower() == 'no website':
        return "No URL"
    
    url = str(url).strip()
    if not url.startswith('http'):
        url = 'https://' + url

    try:
        # We use a standard User-Agent so websites don't immediately block us as a bot
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        
        # 10 second timeout so a dead website doesn't freeze the script
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text()
        
        # Powerful Regex to find emails
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = set(re.findall(email_pattern, text))
        
        # Filter out common false positives (like image files that look like emails)
        valid_emails = [e for e in emails if not e.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        
        if valid_emails:
            return ", ".join(valid_emails)
        return "No email found"
        
    except Exception as e:
        return "Fetch error"


def process_sheet(sheet_name):
    """Processes a single sheet, skipping rows with existing emails."""
    try:
        ss = gc.open(SPREADSHEET_NAME)
        worksheet = ss.worksheet(sheet_name)
    except gspread.exceptions.WorksheetNotFound:
        print(f"❌ Sheet '{sheet_name}' not found.")
        return 0, 0
    except Exception as e:
        print(f"❌ Could not open spreadsheet. Did you put the exact name? Error: {e}")
        return 0, 0
    
    # Get all data from the sheet at once
    data = worksheet.get_all_values()
    if len(data) <= 1:
        print(f"📝 Sheet '{sheet_name}' has no data rows.")
        return 0, 0
    
    # Ensure Column L header exists
    header_row = data[0]
    while len(header_row) < EMAIL_COL_INDEX:
        header_row.append("")
    if header_row[EMAIL_COL_INDEX - 1] == "":
        worksheet.update_cell(1, EMAIL_COL_INDEX, "Extracted Emails")

    rows_to_process = []
    skipped = 0
    
    # Identify which rows need scraping
    for i in range(1, len(data)):
        row = data[i]
        
        # Pad row if it doesn't extend to Column L yet
        while len(row) < EMAIL_COL_INDEX:
            row.append("")
            
        url = row[URL_COL_INDEX - 1]
        current_email = row[EMAIL_COL_INDEX - 1]
        
        # BULLETPROOF CHECK: Only process if Column L is empty
        if current_email.strip() == "":
            if url.strip() != "" and url.strip().lower() != "no website":
                # Save the 1-based row number and the URL
                rows_to_process.append({'row_num': i + 1, 'url': url})
        else:
            skipped += 1
            
    if not rows_to_process:
        print(f"⏭️ {sheet_name}: {skipped} rows skipped. No new URLs to process.")
        return 0, 0
        
    print(f"📊 {sheet_name}: {skipped} skipped. {len(rows_to_process)} URLs ready to scrape.")
    
    results = []
    found_count = 0
    
    # MULTI-THREADING: Scrape 10 websites at the exact same time
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_row = {executor.submit(extract_emails_from_url, item['url']): item for item in rows_to_process}
        
        for future in concurrent.futures.as_completed(future_to_row):
            row_info = future_to_row[future]
            try:
                email_result = future.result()
            except Exception as exc:
                email_result = "Fetch error"
            
            # Prepare the cell update
            results.append(gspread.Cell(row=row_info['row_num'], col=EMAIL_COL_INDEX, value=email_result))
            
            if email_result not in ["No email found", "Fetch error", "No URL"]:
                found_count += 1
                print(f"  ✅ Found on row {row_info['row_num']}: {email_result}")

    # BATCH UPDATE: Write all results to Google Sheets in one single network request
    if results:
        worksheet.update_cells(results)
        
    print(f"✅ {sheet_name} Complete: {len(results)} processed, {found_count} emails found.")
    return len(results), found_count


# --- MAIN RUNNER ---
print("🚀 Starting High-Speed Extraction...")
total_processed = 0
total_found = 0

for name in SHEET_NAMES:
    print(f"\n{'='*40}\n=== PROCESSING SHEET: {name} ===\n{'='*40}")
    proc, fnd = process_sheet(name)
    total_processed += proc
    total_found += fnd

print(f"\n🎉 ALL SHEETS COMPLETE! Processed: {total_processed}, Found: {total_found}")

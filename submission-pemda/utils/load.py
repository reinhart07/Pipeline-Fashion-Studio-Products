import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import logging
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def save_to_csv(df, filename='products.csv'):
    """
    Save DataFrame to CSV file
    
    Args:
        df (pd.DataFrame): Data to save
        filename (str): Output filename
    
    Returns:
        bool: Success status
    """
    try:
        if df.empty:
            logger.warning("DataFrame is empty, nothing to save")
            return False
        
        df.to_csv(filename, index=False)
        logger.info(f"Successfully saved {len(df)} records to {filename}")
        return True
        
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")
        raise

def save_to_google_sheets(df, sheet_url, credentials_file):
    """
    Save DataFrame to Google Sheets
    
    Args:
        df (pd.DataFrame): Data to save
        sheet_url (str): Google Sheets URL
        credentials_file (str): Path to service account JSON file
    
    Returns:
        bool: Success status
    """
    try:
        if df.empty:
            logger.warning("DataFrame is empty, nothing to save to Google Sheets")
            return False
        
        # Setup credentials
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        
        if not os.path.exists(credentials_file):
            logger.error(f"Credentials file not found: {credentials_file}")
            return False
        
        creds = Credentials.from_service_account_file(credentials_file, scopes=scopes)
        client = gspread.authorize(creds)
        
        # Extract sheet ID from URL
        sheet_id = extract_sheet_id(sheet_url)
        if not sheet_id:
            logger.error("Could not extract sheet ID from URL")
            return False
        
        # Open the sheet
        sheet = client.open_by_key(sheet_id)
        worksheet = sheet.get_worksheet(0)  # First worksheet
        
        # Clear existing data
        worksheet.clear()
        
        # Prepare data for upload
        data_to_upload = [df.columns.tolist()] + df.values.tolist()
        
        # Upload data
        worksheet.update('A1', data_to_upload)
        
        logger.info(f"Successfully saved {len(df)} records to Google Sheets")
        return True
        
    except Exception as e:
        logger.error(f"Error saving to Google Sheets: {e}")
        raise

def extract_sheet_id(sheet_url):
    """
    Extract sheet ID from Google Sheets URL
    
    Args:
        sheet_url (str): Google Sheets URL
    
    Returns:
        str: Sheet ID or None if not found
    """
    try:
        import re
        match = re.search(r'/spreadsheets/d/([a-zA-Z0-9-_]+)', sheet_url)
        return match.group(1) if match else None
    except Exception as e:
        logger.error(f"Error extracting sheet ID: {e}")
        return None

def load_main(df, csv_filename='products.csv', sheet_url=None, credentials_file=None):
    """
    Main loading function to save data to multiple destinations
    
    Args:
        df (pd.DataFrame): Cleaned data to save
        csv_filename (str): CSV filename
        sheet_url (str): Google Sheets URL (optional)
        credentials_file (str): Path to service account JSON (optional)
    
    Returns:
        dict: Status of each save operation
    """
    results = {}
    
    try:
        logger.info("Starting data loading process...")
        
        # Save to CSV (required)
        results['csv'] = save_to_csv(df, csv_filename)
        
        # Save to Google Sheets (optional)
        if sheet_url and credentials_file:
            results['google_sheets'] = save_to_google_sheets(df, sheet_url, credentials_file)
        else:
            logger.info("Google Sheets URL or credentials not provided, skipping Google Sheets upload")
            results['google_sheets'] = False
        
        logger.info("Data loading process completed")
        return results
        
    except Exception as e:
        logger.error(f"Error in main loading process: {e}")
        raise
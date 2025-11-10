#!/usr/bin/env python3
"""
ETL Pipeline for Fashion Studio Data
Main script to run the complete ETL process
"""

import logging
import sys
import os

# Add utils directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils.extract import scrape_main
from utils.transform import transform_main
from utils.load import load_main

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """
    Main ETL pipeline execution function
    """
    try:
        logger.info("="*50)
        logger.info("Starting ETL Pipeline Process")
        logger.info("="*50)
        
        # EXTRACT Phase
        logger.info("Phase 1: EXTRACT - Starting web scraping...")
        raw_data = scrape_main()
        
        if not raw_data:
            logger.error("No data extracted, stopping pipeline")
            return False
        
        logger.info(f"Extract phase completed: {len(raw_data)} records extracted")
        
        # TRANSFORM Phase
        logger.info("Phase 2: TRANSFORM - Starting data cleaning...")
        cleaned_data = transform_main(raw_data)
        
        if cleaned_data.empty:
            logger.error("No data after transformation, stopping pipeline")
            return False
        
        logger.info(f"Transform phase completed: {len(cleaned_data)} records after cleaning")
        
        # LOAD Phase
        logger.info("Phase 3: LOAD - Starting data saving...")
        
        # Configuration for saving - Updated with skilled Google Sheet link
        csv_filename = 'Fashion Studio Products.csv'
        sheet_url = 'https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0'
        credentials_file = 'google-sheets-api.json'
        
        # Save data
        load_results = load_main(
            df=cleaned_data,
            csv_filename=csv_filename,
            sheet_url=sheet_url,
            credentials_file=credentials_file
        )
        
        # Report results
        logger.info("Load phase completed:")
        for destination, success in load_results.items():
            status = "SUCCESS" if success else "FAILED"
            logger.info(f"  - {destination.upper()}: {status}")
        
        logger.info("="*50)
        logger.info("ETL Pipeline Process Completed Successfully!")
        logger.info("="*50)
        
        # Display summary
        print("\n" + "="*50)
        print("ETL PIPELINE SUMMARY")
        print("="*50)
        print(f"Records Extracted: {len(raw_data)}")
        print(f"Records After Cleaning: {len(cleaned_data)}")
        print(f"Data Quality: {(len(cleaned_data)/len(raw_data)*100):.1f}%")
        print("\nData Types:")
        print(cleaned_data.dtypes)
        print("\nFirst 5 records:")
        print(cleaned_data.head())
        print("="*50)
        
        return True
        
    except Exception as e:
        logger.error(f"ETL Pipeline failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
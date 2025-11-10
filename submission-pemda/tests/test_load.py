import unittest
import pandas as pd
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
import sys

# Add utils directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from utils.load import (
    save_to_csv,
    save_to_google_sheets,
    extract_sheet_id,
    load_main
)

class TestLoad(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.sample_df = pd.DataFrame({
            'title': ['Product 1', 'Product 2'],
            'price': [800000, 1600000],
            'rating': [4.5, 4.8],
            'colors': [3, 5],
            'size': ['M', 'L'],
            'gender': ['Men', 'Women'],
            'timestamp': ['2024-01-01T00:00:00', '2024-01-01T00:00:00']
        })
        
        self.empty_df = pd.DataFrame()
    
    def test_save_to_csv_success(self):
        """Test successful CSV saving"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_filename = temp_file.name
        
        try:
            result = save_to_csv(self.sample_df, temp_filename)
            
            self.assertTrue(result)
            self.assertTrue(os.path.exists(temp_filename))
            
            # Verify content
            loaded_df = pd.read_csv(temp_filename)
            self.assertEqual(len(loaded_df), 2)
            self.assertEqual(list(loaded_df.columns), list(self.sample_df.columns))
            
        finally:
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)
    
    def test_save_to_csv_empty_dataframe(self):
        """Test saving empty DataFrame to CSV"""
        result = save_to_csv(self.empty_df, 'test.csv')
        self.assertFalse(result)
    
    def test_save_to_csv_invalid_path(self):
        """Test saving to invalid path"""
        with self.assertRaises(Exception):
            save_to_csv(self.sample_df, '/invalid/path/file.csv')
    
    def test_extract_sheet_id_valid_url(self):
        """Test extracting sheet ID from valid URL"""
        url = 'https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0'
        result = extract_sheet_id(url)
        self.assertEqual(result, '1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA')
    
    def test_extract_sheet_id_invalid_url(self):
        """Test extracting sheet ID from invalid URL"""
        url = 'https://invalid-url.com'
        result = extract_sheet_id(url)
        self.assertIsNone(result)
    
    @patch('utils.load.gspread.authorize')
    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_success(self, mock_exists, mock_creds, mock_authorize):
        """Test successful Google Sheets saving"""
        # Mock credentials and client
        mock_exists.return_value = True
        mock_creds.return_value = Mock()
        
        mock_client = Mock()
        mock_authorize.return_value = mock_client
        
        mock_sheet = Mock()
        mock_worksheet = Mock()
        mock_client.open_by_key.return_value = mock_sheet
        mock_sheet.get_worksheet.return_value = mock_worksheet
        
        sheet_url = 'https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0'
        credentials_file = 'test_creds.json'
        
        result = save_to_google_sheets(self.sample_df, sheet_url, credentials_file)
        
        self.assertTrue(result)
        mock_worksheet.clear.assert_called_once()
        mock_worksheet.update.assert_called_once()
    
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_no_credentials(self, mock_exists):
        """Test Google Sheets saving without credentials file"""
        mock_exists.return_value = False
        
        sheet_url = 'https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0'
        credentials_file = 'nonexistent.json'
        
        result = save_to_google_sheets(self.sample_df, sheet_url, credentials_file)
        self.assertFalse(result)
    
    def test_save_to_google_sheets_empty_dataframe(self):
        """Test Google Sheets saving with empty DataFrame"""
        sheet_url = 'https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0'
        credentials_file = 'test_creds.json'
        
        result = save_to_google_sheets(self.empty_df, sheet_url, credentials_file)
        self.assertFalse(result)
    
    @patch('utils.load.gspread.authorize')
    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_invalid_url(self, mock_exists, mock_creds, mock_authorize):
        """Test Google Sheets saving with invalid URL"""
        mock_exists.return_value = True
        mock_creds.return_value = Mock()
        mock_authorize.return_value = Mock()  # Mock gspread client
        
        sheet_url = 'https://invalid-url.com'
        credentials_file = 'test_creds.json'
        
        result = save_to_google_sheets(self.sample_df, sheet_url, credentials_file)
        self.assertFalse(result)
    
    @patch('utils.load.save_to_google_sheets')
    @patch('utils.load.save_to_csv')
    def test_load_main_csv_only(self, mock_save_csv, mock_save_sheets):
        """Test main load function with CSV only"""
        mock_save_csv.return_value = True
        
        result = load_main(self.sample_df, csv_filename='test.csv')
        
        self.assertTrue(result['csv'])
        self.assertFalse(result['google_sheets'])
        mock_save_csv.assert_called_once_with(self.sample_df, 'test.csv')
        mock_save_sheets.assert_not_called()
    
    @patch('utils.load.save_to_google_sheets')
    @patch('utils.load.save_to_csv')
    def test_load_main_csv_and_sheets(self, mock_save_csv, mock_save_sheets):
        """Test main load function with both CSV and Google Sheets"""
        mock_save_csv.return_value = True
        mock_save_sheets.return_value = True
        
        result = load_main(
            self.sample_df, 
            csv_filename='test.csv',
            sheet_url='https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0',
            credentials_file='test_creds.json'
        )
        
        self.assertTrue(result['csv'])
        self.assertTrue(result['google_sheets'])
        mock_save_csv.assert_called_once()
        mock_save_sheets.assert_called_once()
    
    @patch('utils.load.save_to_csv')
    def test_load_main_csv_failure(self, mock_save_csv):
        """Test main load function with CSV failure"""
        mock_save_csv.side_effect = Exception("CSV save failed")
        
        with self.assertRaises(Exception):
            load_main(self.sample_df, csv_filename='test.csv')
    
    @patch('utils.load.save_to_google_sheets')
    @patch('utils.load.save_to_csv')
    def test_load_main_sheets_failure(self, mock_save_csv, mock_save_sheets):
        """Test main load function with Google Sheets failure"""
        mock_save_csv.return_value = True
        mock_save_sheets.side_effect = Exception("Sheets save failed")
        
        with self.assertRaises(Exception):
            load_main(
                self.sample_df,
                csv_filename='test.csv',
                sheet_url='https://docs.google.com/spreadsheets/d/1Uj7_9mXjyzaI0wWqxhz8Dr-q66B9YMblievCO07ndHA/edit?gid=0#gid=0',
                credentials_file='test_creds.json'
            )

if __name__ == '__main__':
    unittest.main()
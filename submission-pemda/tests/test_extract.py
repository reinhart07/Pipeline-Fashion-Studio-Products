import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add utils directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from utils.extract import (
    extract_single_product, 
    extract_rating, 
    extract_colors, 
    extract_size, 
    extract_gender,
    extract_products_from_page,
    scrape_product_data
)
from bs4 import BeautifulSoup

class TestExtract(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.sample_html = """
        <div class="collection-card">
            <h3 class="product-title">Test Product</h3>
            <span class="price">$50.00</span>
            <p>Rating: ⭐ 4.5 / 5</p>
            <p>3 Colors</p>
            <p>Size: M</p>
            <p>Gender: Men</p>
        </div>
        """
        self.soup = BeautifulSoup(self.sample_html, 'html.parser')
        self.card = self.soup.find('div', class_='collection-card')
    
    def test_extract_rating_valid(self):
        """Test extracting valid rating"""
        rating_elem = Mock()
        rating_elem.get_text.return_value = "Rating: ⭐ 4.5 / 5"
        result = extract_rating(rating_elem)
        self.assertEqual(result, "4.5")
    
    def test_extract_rating_invalid(self):
        """Test extracting invalid rating"""
        rating_elem = Mock()
        rating_elem.get_text.return_value = "Invalid Rating"
        result = extract_rating(rating_elem)
        self.assertEqual(result, "Invalid Rating")
    
    def test_extract_rating_none(self):
        """Test extracting rating when element is None"""
        result = extract_rating(None)
        self.assertEqual(result, "Invalid Rating")
    
    def test_extract_colors_valid(self):
        """Test extracting valid colors"""
        colors_elem = Mock()
        colors_elem.get_text.return_value = "3 Colors"
        result = extract_colors(colors_elem)
        self.assertEqual(result, "3")
    
    def test_extract_colors_none(self):
        """Test extracting colors when element is None"""
        result = extract_colors(None)
        self.assertEqual(result, "0")
    
    def test_extract_size_valid(self):
        """Test extracting valid size"""
        size_elem = Mock()
        size_elem.get_text.return_value = "Size: M"
        result = extract_size(size_elem)
        self.assertEqual(result, "M")
    
    def test_extract_size_none(self):
        """Test extracting size when element is None"""
        result = extract_size(None)
        self.assertEqual(result, "Unknown")
    
    def test_extract_gender_valid(self):
        """Test extracting valid gender"""
        gender_elem = Mock()
        gender_elem.get_text.return_value = "Gender: Men"
        result = extract_gender(gender_elem)
        self.assertEqual(result, "Men")
    
    def test_extract_gender_none(self):
        """Test extracting gender when element is None"""
        result = extract_gender(None)
        self.assertEqual(result, "Unknown")
    
    @patch('utils.extract.datetime')
    def test_extract_single_product_valid(self, mock_datetime):
        """Test extracting a valid single product"""
        mock_datetime.now.return_value.isoformat.return_value = "2024-01-01T00:00:00"
        
        result = extract_single_product(self.card, "2024-01-01T00:00:00")
        
        self.assertIsNotNone(result)
        self.assertEqual(result['title'], 'Test Product')
        self.assertEqual(result['price'], '$50.00')
        self.assertEqual(result['timestamp'], '2024-01-01T00:00:00')
    
    def test_extract_single_product_invalid_title(self):
        """Test extracting product with invalid title"""
        invalid_html = """
        <div class="collection-card">
            <h3 class="product-title">Unknown Product</h3>
            <span class="price">$50.00</span>
        </div>
        """
        soup = BeautifulSoup(invalid_html, 'html.parser')
        card = soup.find('div', class_='collection-card')
        
        result = extract_single_product(card, "2024-01-01T00:00:00")
        self.assertIsNone(result)
    
    @patch('utils.extract.extract_single_product')
    def test_extract_products_from_page(self, mock_extract):
        """Test extracting products from a page"""
        mock_extract.return_value = {'title': 'Test Product', 'price': '$50.00'}
        
        html = """
        <div>
            <div class="collection-card">Product 1</div>
            <div class="collection-card">Product 2</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        result = extract_products_from_page(soup)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(mock_extract.call_count, 2)
    
    @patch('utils.extract.requests.get')
    @patch('utils.extract.extract_products_from_page')
    def test_scrape_product_data_success(self, mock_extract_page, mock_get):
        """Test successful scraping of product data"""
        # Mock successful HTTP response
        mock_response = Mock()
        mock_response.content = "<html><body>Test</body></html>"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Mock product extraction
        mock_extract_page.side_effect = [
            [{'title': 'Product 1'}],  # First page has products
            []  # Second page is empty, should stop
        ]
        
        result = scrape_product_data("http://test.com", max_pages=2)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['title'], 'Product 1')
    
    @patch('utils.extract.requests.get')
    def test_scrape_product_data_request_error(self, mock_get):
        """Test scraping with request error"""
        # Mock request exception
        mock_get.side_effect = Exception("Connection error")
        
        with self.assertRaises(Exception):
            scrape_product_data("http://test.com", max_pages=1)

if __name__ == '__main__':
    unittest.main()
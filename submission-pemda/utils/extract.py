import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def scrape_product_data(url, max_pages=50):
    """
    Scrape product data from fashion studio website
    
    Args:
        url (str): Base URL of the website
        max_pages (int): Maximum number of pages to scrape
    
    Returns:
        list: List of dictionaries containing product data
    """
    all_products = []
    
    try:
        for page in range(1, max_pages + 1):
            # Fix URL pattern - use correct format without query parameters
            if page == 1:
                page_url = url  # First page: https://fashion-studio.dicoding.dev/
            else:
                # Subsequent pages: https://fashion-studio.dicoding.dev/page2
                page_url = f"{url}page{page}"
            
            logger.info(f"Scraping page {page}: {page_url}")
            
            try:
                response = requests.get(page_url, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                products = extract_products_from_page(soup)
                
                if not products:
                    logger.info(f"No products found on page {page}, stopping")
                    break
                    
                all_products.extend(products)
                time.sleep(1)  # Be respectful to the server
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Error scraping page {page}: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Unexpected error in scrape_product_data: {e}")
        raise
    
    return all_products

def extract_products_from_page(soup):
    """
    Extract product information from a single page
    
    Args:
        soup: BeautifulSoup object of the page
    
    Returns:
        list: List of product dictionaries
    """
    products = []
    timestamp = datetime.now().isoformat()
    
    try:
        # Find all product cards
        product_cards = soup.find_all('div', class_='collection-card')
        
        for card in product_cards:
            try:
                product = extract_single_product(card, timestamp)
                if product:
                    products.append(product)
            except Exception as e:
                logger.warning(f"Error extracting product: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Error extracting products from page: {e}")
        
    return products

def extract_single_product(card, timestamp):
    """
    Extract data from a single product card
    
    Args:
        card: BeautifulSoup element of product card
        timestamp (str): Timestamp of extraction
    
    Returns:
        dict: Product data dictionary
    """
    try:
        # Extract title
        title_elem = card.find('h3', class_='product-title')
        title = title_elem.get_text(strip=True) if title_elem else "Unknown Product"
        
        # Skip invalid products
        if title == "Unknown Product":
            return None
        
        # Extract price
        price_elem = card.find('span', class_='price')
        price_text = price_elem.get_text(strip=True) if price_elem else "Price Unavailable"
        
        # Skip products with invalid price
        if price_text == "Price Unavailable":
            return None
        
        # Extract rating
        rating_elem = card.find('p', string=lambda text: text and 'Rating:' in text)
        rating = extract_rating(rating_elem)
        
        # Extract colors
        colors_elem = card.find('p', string=lambda text: text and 'Colors' in text)
        colors = extract_colors(colors_elem)
        
        # Extract size
        size_elem = card.find('p', string=lambda text: text and 'Size:' in text)
        size = extract_size(size_elem)
        
        # Extract gender
        gender_elem = card.find('p', string=lambda text: text and 'Gender:' in text)
        gender = extract_gender(gender_elem)
        
        return {
            'title': title,
            'price': price_text,
            'rating': rating,
            'colors': colors,
            'size': size,
            'gender': gender,
            'timestamp': timestamp
        }
        
    except Exception as e:
        logger.error(f"Error extracting single product: {e}")
        return None

def extract_rating(rating_elem):
    """Extract and clean rating value"""
    if not rating_elem:
        return "Invalid Rating"
    
    rating_text = rating_elem.get_text(strip=True)
    if 'Invalid Rating' in rating_text:
        return "Invalid Rating"
    
    # Extract numeric rating (e.g., "Rating: ⭐ 4.8 / 5" -> "4.8")
    parts = rating_text.split()
    for part in parts:
        try:
            if '.' in part and part.replace('.', '').isdigit():
                return part
        except:
            continue
    
    return "Invalid Rating"

def extract_colors(colors_elem):
    """Extract number of colors"""
    if not colors_elem:
        return "0"
    
    colors_text = colors_elem.get_text(strip=True)
    # Extract number from "5 Colors" -> "5"
    parts = colors_text.split()
    for part in parts:
        if part.isdigit():
            return part
    
    return "0"

def extract_size(size_elem):
    """Extract size information"""
    if not size_elem:
        return "Unknown"
    
    size_text = size_elem.get_text(strip=True)
    # Remove "Size: " prefix
    return size_text.replace("Size: ", "").strip()

def extract_gender(gender_elem):
    """Extract gender information"""
    if not gender_elem:
        return "Unknown"
    
    gender_text = gender_elem.get_text(strip=True)
    # Remove "Gender: " prefix
    return gender_text.replace("Gender: ", "").strip()

def scrape_main():
    """
    Main function to scrape all product data
    
    Returns:
        list: Complete list of scraped products
    """
    try:
        base_url = "https://fashion-studio.dicoding.dev/"
        logger.info("Starting web scraping process...")
        
        products = scrape_product_data(base_url, max_pages=50)
        logger.info(f"Successfully scraped {len(products)} products")
        
        return products
        
    except Exception as e:
        logger.error(f"Error in main scraping process: {e}")
        raise
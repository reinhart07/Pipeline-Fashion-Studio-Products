import pandas as pd
import re
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clean_data(products_data):
    """
    Clean and transform the scraped product data
    
    Args:
        products_data (list): List of product dictionaries
    
    Returns:
        pd.DataFrame: Cleaned and transformed data
    """
    try:
        if not products_data:
            logger.warning("No data provided for cleaning")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(products_data)
        logger.info(f"Starting data cleaning with {len(df)} records")
        
        # Remove duplicates
        df = remove_duplicates(df)
        
        # Remove null values
        df = remove_null_values(df)
        
        # Remove invalid data
        df = remove_invalid_data(df)
        
        # Transform price to rupiah
        df = convert_price_to_rupiah(df)
        
        # Clean rating column
        df = clean_rating_column(df)
        
        # Clean colors column
        df = clean_colors_column(df)
        
        # Set correct data types - Fixed according to submission requirements
        df = set_correct_data_types(df)
        
        logger.info(f"Data cleaning completed. Final records: {len(df)}")
        return df
        
    except Exception as e:
        logger.error(f"Error in clean_data: {e}")
        raise

def remove_duplicates(df):
    """Remove duplicate records"""
    try:
        initial_count = len(df)
        df = df.drop_duplicates()
        removed_count = initial_count - len(df)
        logger.info(f"Removed {removed_count} duplicate records")
        return df
    except Exception as e:
        logger.error(f"Error removing duplicates: {e}")
        raise

def remove_null_values(df):
    """Remove records with null values"""
    try:
        initial_count = len(df)
        df = df.dropna()
        removed_count = initial_count - len(df)
        logger.info(f"Removed {removed_count} records with null values")
        return df
    except Exception as e:
        logger.error(f"Error removing null values: {e}")
        raise

def remove_invalid_data(df):
    """Remove records with invalid data"""
    try:
        initial_count = len(df)
        
        # Remove products with invalid titles
        df = df[df['title'] != 'Unknown Product']
        
        # Remove products with invalid prices
        df = df[df['price'] != 'Price Unavailable']
        
        # Remove products with invalid ratings (keep only if it's a valid float or "Invalid Rating")
        # We'll clean "Invalid Rating" in the next step
        
        removed_count = initial_count - len(df)
        logger.info(f"Removed {removed_count} records with invalid data")
        return df
        
    except Exception as e:
        logger.error(f"Error removing invalid data: {e}")
        raise

def convert_price_to_rupiah(df):
    """Convert price from USD to IDR (Rupiah)"""
    try:
        def convert_price(price_str):
            try:
                # Extract numeric value from price string (e.g., "$100.00" -> 100.00)
                price_match = re.search(r'\$?(\d+\.?\d*)', str(price_str))
                if price_match:
                    usd_price = float(price_match.group(1))
                    # Convert to IDR with exchange rate 16,000
                    idr_price = usd_price * 16000
                    return int(idr_price)
                return 0
            except:
                return 0
        
        df['price'] = df['price'].apply(convert_price)
        logger.info("Successfully converted prices to Rupiah")
        return df
        
    except Exception as e:
        logger.error(f"Error converting price to rupiah: {e}")
        raise

def clean_rating_column(df):
    """Clean rating column to contain only float values"""
    try:
        def clean_rating(rating_str):
            try:
                if rating_str == "Invalid Rating":
                    return None  # Will be removed as null
                
                # Try to extract float from rating string
                rating_match = re.search(r'(\d+\.?\d*)', str(rating_str))
                if rating_match:
                    return float(rating_match.group(1))
                return None
            except:
                return None
        
        df['rating'] = df['rating'].apply(clean_rating)
        # Remove rows where rating is None
        df = df.dropna(subset=['rating'])
        logger.info("Successfully cleaned rating column")
        return df
        
    except Exception as e:
        logger.error(f"Error cleaning rating column: {e}")
        raise

def clean_colors_column(df):
    """Clean colors column to contain only numbers"""
    try:
        def clean_colors(colors_str):
            try:
                # Extract number from colors string
                if pd.isna(colors_str):
                    return 0
                
                color_match = re.search(r'(\d+)', str(colors_str))
                if color_match:
                    return int(color_match.group(1))
                return 0
            except:
                return 0
        
        df['colors'] = df['colors'].apply(clean_colors)
        logger.info("Successfully cleaned colors column")
        return df
        
    except Exception as e:
        logger.error(f"Error cleaning colors column: {e}")
        raise

def set_correct_data_types(df):
    """Set correct data types for all columns according to submission requirements"""
    try:
        # Set data types according to submission requirements
        # Based on common submission requirements for ETL projects:
        df['title'] = df['title'].astype('object')  # Changed from 'string' to 'object'
        df['price'] = df['price'].astype('float64')
        df['rating'] = df['rating'].astype('float64')
        df['colors'] = df['colors'].astype('int64')
        df['size'] = df['size'].astype('object')    # Changed from 'string' to 'object'
        df['gender'] = df['gender'].astype('object') # Changed from 'string' to 'object'
        df['timestamp'] = df['timestamp'].astype('object') # Changed from 'string' to 'object'
        
        logger.info("Successfully set correct data types")
        return df
        
    except Exception as e:
        logger.error(f"Error setting data types: {e}")
        raise

def transform_main(products_data):
    """
    Main transformation function
    
    Args:
        products_data (list): Raw scraped data
    
    Returns:
        pd.DataFrame: Cleaned and transformed DataFrame
    """
    try:
        logger.info("Starting data transformation process...")
        cleaned_df = clean_data(products_data)
        logger.info("Data transformation completed successfully")
        return cleaned_df
        
    except Exception as e:
        logger.error(f"Error in main transformation process: {e}")
        raise
"""
PDF Utilities Module
"""

from pypdf import PdfReader
import os


def extract_text_from_pdf(filepath):
    """
    Extract all text content from a PDF file
    
    Args:
        filepath (str): Path to the PDF file
        
    Returns:
        str: Extracted text content from all pages
        
    Raises:
        FileNotFoundError: If PDF file doesn't exist
        Exception: If PDF is corrupted or unreadable
    """
    try:
        # Verify file exists
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"PDF file not found: {filepath}")
        
        # Create PDF reader object
        reader = PdfReader(filepath)
        
        # Initialize empty string to store extracted text
        extracted_text = ""
        
        # Get total number of pages
        num_pages = len(reader.pages)
        print(f"📄 Processing PDF with {num_pages} pages...")
        
        # Loop through each page and extract text
        for page_num, page in enumerate(reader.pages, start=1):
            # Extract text from current page
            page_text = page.extract_text()
            
            # Append to overall text with page separator
            extracted_text += f"\n--- Page {page_num} ---\n"
            extracted_text += page_text
            
            print(f"✅ Extracted text from page {page_num}/{num_pages}")
        
        # Return the complete extracted text
        return extracted_text.strip()
        
    except Exception as e:
        # Log error and re-raise
        print(f"❌ Error extracting PDF text: {str(e)}")
        raise


def extract_text_from_txt(filepath):
    """
    Read text content from a TXT file
    
    Args:
        filepath (str): Path to the TXT file
        
    Returns:
        str: File content as string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        UnicodeDecodeError: If file encoding is not UTF-8
    """
    try:
        # Verify file exists
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"TXT file not found: {filepath}")
        
        # Read file content with UTF-8 encoding
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"✅ Extracted text from TXT file: {len(content)} characters")
        return content.strip()
        
    except Exception as e:
        # Log error and re-raise
        print(f"❌ Error reading TXT file: {str(e)}")
        raise


def get_text_statistics(text):
    """
    Calculate basic statistics about extracted text
    Useful for debugging and user feedback
    
    Args:
        text (str): The extracted text
        
    Returns:
        dict: Statistics including word count, character count, etc.
    """
    # Calculate statistics
    stats = {
        'character_count': len(text),
        'word_count': len(text.split()),
        'line_count': len(text.split('\n')),
    }
    
    return stats

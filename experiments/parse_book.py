import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
import os
import warnings

def parse_epub(file_path):
    """Parses an EPUB file and returns metadata and cleaned text content."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Suppress warnings from ebooklib
    warnings.filterwarnings('ignore', category=UserWarning)
    warnings.filterwarnings('ignore', category=FutureWarning)

    book = epub.read_epub(file_path)
    
    # Extract Metadata
    metadata = {
        "title": book.get_metadata('DC', 'title')[0][0] if book.get_metadata('DC', 'title') else "Unknown Title",
        "creator": book.get_metadata('DC', 'creator')[0][0] if book.get_metadata('DC', 'creator') else "Unknown Author",
    }
    
    # Extract Content
    chapters = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), 'html.parser')
            # Remove script and style elements
            for script_or_style in soup(["script", "style"]):
                script_or_style.decompose()
            
            # Get text and clean up whitespace
            text = soup.get_text(separator='\n')
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = '\n'.join(chunk for chunk in chunks if chunk)
            
            if clean_text:
                chapters.append({
                    "id": item.get_id(),
                    "content": clean_text
                })
    
    return metadata, chapters

if __name__ == "__main__":
    # Adjusted path to point to data folder from experiments folder
    book_path = os.path.join(os.path.dirname(__file__), "..", "data", "books", "Atomic Habits - James Clear.epub")
    
    try:
        meta, content = parse_epub(book_path)
        print(f"Book Title: {meta['title']}")
        print(f"Author: {meta['creator']}")
        print(f"Total Chapters/Sections extracted: {len(content)}")
        
        # Combine all content for a quick preview
        full_text = "\n\n".join([chap['content'] for chap in content])
        print(f"\nPreview (first 500 chars):\n{'='*30}")
        print(full_text[:500] + "...")
        
        print(f"\n{'='*30}")
        print(f"Total characters: {len(full_text)}")
    except Exception as e:
        print(f"Error parsing EPUB: {e}")

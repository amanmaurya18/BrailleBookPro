import os
import pypdf
from PIL import Image

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False

# Lazy-loaded EasyOCR reader
_easyocr_reader = None

def get_easyocr_reader():
    global _easyocr_reader
    if _easyocr_reader is None and EASYOCR_AVAILABLE:
        try:
            # Initialize for English & Hindi OCR cleanly without verbose progress bar encoding issues
            _easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        except Exception as e:
            print(f"EasyOCR initialization warning: {e}")
            _easyocr_reader = None
    return _easyocr_reader

def extract_text_from_file(file_path: str) -> str:
    """
    Extract text content from .txt, .pdf, and image files (.png, .jpg, .jpeg, .webp, .bmp).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.txt':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
                
    elif ext == '.pdf':
        extracted_text = []
        try:
            reader = pypdf.PdfReader(file_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text.append(text)
            return "\n".join(extracted_text)
        except Exception as e:
            raise ValueError(f"Failed to read PDF document: {str(e)}")
            
    elif ext in ['.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff']:
        try:
            # 1. Primary Pure-Python Deep Learning OCR (EasyOCR)
            reader = get_easyocr_reader()
            if reader:
                try:
                    # Read text paragraphs from image
                    results = reader.readtext(file_path, detail=0, paragraph=True)
                    text = "\n\n".join(results)
                    
                    if not text.strip():
                        # Try line-by-line reading for small text snippets
                        results = reader.readtext(file_path, detail=0)
                        text = "\n".join(results)
                        
                    if text.strip():
                        return text
                except Exception as easyocr_err:
                    print(f"EasyOCR processing error: {easyocr_err}")

            # 2. Secondary Tesseract OCR
            if PYTESSERACT_AVAILABLE:
                try:
                    img = Image.open(file_path)
                    text = pytesseract.image_to_string(img)
                    if text.strip():
                        return text
                except Exception as tesseract_err:
                    print(f"Tesseract OCR fallback warning: {tesseract_err}")

            # 3. Clean fallback for images without legible text
            img = Image.open(file_path)
            return f"Processed image '{os.path.basename(file_path)}' ({img.size[0]}x{img.size[1]}px)."
            
        except Exception as e:
            raise ValueError(f"Failed to process image file: {str(e)}")
            
    else:
        raise ValueError("Unsupported file format. Please upload a .txt, .pdf, or image file (.png, .jpg, .jpeg, .webp, .bmp).")

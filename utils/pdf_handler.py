from fpdf import FPDF
import fitz  # PyMuPDF
import os

def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text.strip()
    except Exception as e:
        print(f"PDF Extraction error: {e}")
        return ""

def create_pdf(text, output_path):
    try:
        # Using fpdf2 for better support
        pdf = FPDF()
        pdf.add_page()
        
        # Try to load a Unicode font if it exists, otherwise fallback to Helvetica
        # Note: Hindi/Kannada/etc. require a specific .ttf font file to render correctly in PDF
        font_path = "C:\\Windows\\Fonts\\arial.ttf"
        if os.path.exists(font_path):
            pdf.add_font("ArialUnicode", "", font_path)
            pdf.set_font("ArialUnicode", size=12)
        else:
            pdf.set_font("Helvetica", size=12)
            
        pdf.multi_cell(0, 10, text)
        pdf.output(output_path)
        return output_path
    except Exception as e:
        print(f"PDF Creation error: {e}")
        return None

"""
PDF Processing Module
Extracts text from Admission Booklet PDF and prepares it for RAG
"""

import pdfplumber
import os
from typing import List, Dict


class PDFProcessor:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text_chunks = []
    
    def extract_text(self) -> str:
        """Extract all text from PDF"""
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")
        
        full_text = ""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"
        except Exception as e:
            print(f"Error reading PDF with pdfplumber: {e}")
            # Fallback to PyPDF2
            try:
                import PyPDF2
                with open(self.pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        full_text += page.extract_text() + "\n"
            except Exception as e2:
                raise Exception(f"Failed to read PDF: {e2}")
        
        return full_text
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, str]]:
        """Split text into overlapping chunks for better retrieval"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            
            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "chunk_id": len(chunks),
                    "start_idx": i
                })
        
        return chunks
    
    def process(self) -> List[Dict[str, str]]:
        """Main processing function"""
        print(f"Processing PDF: {self.pdf_path}")
        text = self.extract_text()
        print(f"Extracted {len(text)} characters from PDF")
        
        self.text_chunks = self.chunk_text(text)
        print(f"Created {len(self.text_chunks)} text chunks")
        
        return self.text_chunks


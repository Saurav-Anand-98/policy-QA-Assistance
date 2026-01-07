"""
Document Parser Module
Function: parseText()
Purpose: Parse policy documents (PDF/TXT) into structured sections
"""

import re
from pathlib import Path
from typing import Dict, Optional


class PolicyParser:
    """
    Parse policy documents into structured sections
    """
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.raw_text = ""
        self.sections: Dict[str, str] = {}
        self.metadata: Dict[str, any] = {}
    
    def parse_text(self) -> bool:
        """
        Main parsing function
        Returns: True if successful, False otherwise
        """
        try:
            # Step 1: Extract text based on file type
            if not self._extract_text():
                return False
            
            # Step 2: Extract sections
            self._extract_sections()
            
            # Step 3: Generate metadata
            self._generate_metadata()
            
            return True
            
        except Exception as e:
            print(f"❌ Parse error: {e}")
            return False
    
    def _extract_text(self) -> bool:
        """Extract text from file"""
        file_ext = Path(self.filepath).suffix.lower()
        
        try:
            if file_ext == '.pdf':
                self.raw_text = self._extract_from_pdf()
            elif file_ext in ['.txt', '.text']:
                self.raw_text = self._extract_from_txt()
            else:
                print(f"❌ Unsupported file type: {file_ext}")
                return False
            
            if len(self.raw_text) < 100:
                print("⚠️  Warning: Very little text extracted")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Text extraction error: {e}")
            return False
    
    def _extract_from_pdf(self) -> str:
        """Extract text from PDF"""
        try:
            import PyPDF2
        except ImportError:
            print("📦 Installing PyPDF2...")
            import os, sys
            os.system(f"{sys.executable} -m pip install PyPDF2 -q")
            import PyPDF2
        
        text = ""
        with open(self.filepath, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        
        return text
    
    def _extract_from_txt(self) -> str:
        """Extract text from TXT"""
        with open(self.filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    def _extract_sections(self):
        """Extract sections from text"""
        # Pattern 1: Numbered sections (1. SECTION NAME)
        pattern1 = r'(\d+\.\s*[A-Z][A-Z\s]+)\n(.*?)(?=\n\d+\.\s*[A-Z]|\Z)'
        matches = list(re.finditer(pattern1, self.raw_text, re.DOTALL))
        
        if matches:
            for match in matches:
                title = match.group(1).strip()
                content = match.group(2).strip()
                if content:
                    self.sections[title] = content
            return
        
        # Pattern 2: Split by paragraphs if no sections found
        self._split_by_paragraphs()
    
    def _split_by_paragraphs(self):
        """Split text into paragraph-based sections"""
        paragraphs = self.raw_text.split('\n\n')
        chunk_size = 1000
        current_chunk = ""
        chunk_num = 1
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk.strip():
                    self.sections[f"Section {chunk_num}"] = current_chunk.strip()
                    chunk_num += 1
                current_chunk = para + "\n\n"
        
        # Add last chunk
        if current_chunk.strip():
            self.sections[f"Section {chunk_num}"] = current_chunk.strip()
        
        # Fallback: If no sections, use full document
        if not self.sections:
            self.sections["Full Document"] = self.raw_text
    
    def _generate_metadata(self):
        """Generate document metadata"""
        self.metadata = {
            "filename": Path(self.filepath).name,
            "total_chars": len(self.raw_text),
            "total_sections": len(self.sections),
            "avg_section_length": len(self.raw_text) // max(len(self.sections), 1)
        }
    
    def get_sections(self) -> Dict[str, str]:
        """Get all sections"""
        return self.sections
    
    def get_metadata(self) -> Dict:
        """Get document metadata"""
        return self.metadata
    
    def get_raw_text(self) -> str:
        """Get raw document text"""
        return self.raw_text

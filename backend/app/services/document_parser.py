import io
import re
from pathlib import Path
from typing import List, Tuple, Optional
import chardet
import docx
import pdfplumber
# TODO проверить импорт этой либы. че то внутри у нее не подгружается. обновить requirements в случае чего
# import fitz  # PyMuPDF

from app.config import settings


class DocumentParser:

    @staticmethod
    def detect_encoding(file_bytes: bytes) -> str:
        result = chardet.detect(file_bytes)
        encoding = result['encoding']

        if encoding:
            encoding = encoding.lower()
            if 'windows-1251' in encoding or 'cp1251' in encoding:
                return 'cp1251'
            elif 'utf-8' in encoding:
                return 'utf-8'
            elif 'utf-16' in encoding:
                return 'utf-16'
            elif 'koi8' in encoding:
                return 'koi8-r'
            elif 'iso-8859' in encoding:
                return 'iso-8859-5'

        return encoding or 'utf-8'

    @staticmethod
    def parse_docx(file_content: bytes) -> Tuple[str, List[Tuple[str, int]]]:

        try:
            doc = docx.Document(io.BytesIO(file_content))
            lines = []
            full_text = []
            current_page = 1

            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    lines.append((text, current_page))
                    full_text.append(text)

                if len(lines) % 40 == 0:
                    current_page += 1

            return '\n'.join(full_text), lines

        except Exception as e:
            raise ValueError(f"Failed to parse DOCX: {str(e)}")

    # @staticmethod
    # def parse_pdf(file_content: bytes) -> Tuple[str, List[Tuple[str, int]]]:
    #
    #     try:
    #         pdf_file = io.BytesIO(file_content)
    #         lines = []
    #         full_text = []
    #
    #         with pdfplumber.open(pdf_file) as pdf:
    #             for page_num, page in enumerate(pdf.pages, start=1):
    #                 text = page.extract_text()
    #                 if text:
    #                     page_lines = text.split('\n')
    #                     for line in page_lines:
    #                         line = line.strip()
    #                         if line:
    #                             lines.append((line, page_num))
    #                             full_text.append(line)
    #
    #         if full_text:
    #             return '\n'.join(full_text), lines
    #
    #         pdf_file = io.BytesIO(file_content)
    #         doc = fitz.open(stream=pdf_file, filetype="pdf")
    #         lines = []
    #         full_text = []
    #
    #         for page_num in range(len(doc)):
    #             page = doc[page_num]
    #             text = page.get_text()
    #             page_lines = text.split('\n')
    #
    #             for line in page_lines:
    #                 line = line.strip()
    #                 if line:
    #                     lines.append((line, page_num + 1))
    #                     full_text.append(line)
    #
    #         return '\n'.join(full_text), lines
    #
    #     except Exception as e:
    #         raise ValueError(f"Failed to parse PDF: {str(e)}")

    @classmethod
    def parse_document(cls, file_content: bytes, filename: str) -> Tuple[str, List[Tuple[str, int]], int]:

        file_ext = Path(filename).suffix.lower()

        if file_ext not in settings.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {file_ext}. Supported: {settings.SUPPORTED_FORMATS}")

        if file_ext == '.docx':
            text, lines = cls.parse_docx(file_content)
            total_pages = (len(lines) // 40) + 1
        elif file_ext == '.pdf':
            text, lines = cls.parse_pdf(file_content)
            total_pages = max(line[1] for line in lines) if lines else 0
        else:
            raise ValueError(f"Unsupported format: {file_ext}")

        if total_pages > settings.MAX_PAGES:
            raise ValueError(f"Document exceeds maximum page limit ({settings.MAX_PAGES} pages)")

        return text, lines, total_pages

    @staticmethod
    def clean_text(text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s\.\,\!\?\-\:\;\(\)\"\'А-Яа-яЁё]', '', text)
        return text.strip()
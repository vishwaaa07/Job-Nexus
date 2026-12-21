from io import BytesIO
from pathlib import Path
from docx import Document
from pypdf import PdfReader
MAX_FILE_BYTES = 6 * 1024 * 1024
MAX_PDF_PAGES = 12

def read_upload(upload):
    filename = upload.filename or ''
    suffix = Path(filename).suffix.lower()
    content = upload.read(MAX_FILE_BYTES + 1)
    if not content:
        raise ValueError('The selected file is empty.')
    if len(content) > MAX_FILE_BYTES:
        raise ValueError('Please choose a document smaller than 6 MB.')
    if suffix == '.txt':
        return content.decode('utf-8-sig', errors='replace')
    if suffix == '.pdf':
        reader = PdfReader(BytesIO(content))
        if len(reader.pages) > MAX_PDF_PAGES:
            raise ValueError(f'Please use a PDF with {MAX_PDF_PAGES} pages or fewer.')
        text = '\n'.join((page.extract_text() or '' for page in reader.pages))
        if not text.strip():
            raise ValueError('No selectable text was found. Try a text-based PDF or paste the text instead.')
        return text
    if suffix == '.docx':
        document = Document(BytesIO(content))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            paragraphs.extend((' | '.join((cell.text.strip() for cell in row.cells)) for row in table.rows))
        text = '\n'.join(paragraphs)
        if not text.strip():
            raise ValueError('No readable text was found in this DOCX document.')
        return text
    raise ValueError('Use a PDF, DOCX, or TXT document.')

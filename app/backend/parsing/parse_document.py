from pathlib import Path
from .pdf_parser import parse_pdf
from .office_parser import parse_word
from .tabular_parser import parse_csv, parse_excel


def parse_document(file_path: str) -> dict:
    """
    Unified entry point for document parsing.
    Detects file type by extension and routes to the correct parser.

    Returns a dict with shape:
      - type: 'document' | 'tabular'
      - source: filename
      - format: 'pdf' | 'docx' | 'xlsx' | 'csv'
      - content (documents): markdown string
      - sheets (tabular): dict of {sheet_name: DataFrame}
      - metadata: dict of stats
    """
    ext = Path(file_path).suffix.lower()

    parsers = {
        ".pdf": parse_pdf,
        ".docx": parse_word,
        ".xlsx": parse_excel,
        ".csv": parse_csv,
    }

    if ext not in parsers:
        raise ValueError(f"Unsupported file type: {ext}")

    return parsers[ext](file_path)

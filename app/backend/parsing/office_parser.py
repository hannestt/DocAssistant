from pathlib import Path
from docling.document_converter import DocumentConverter


def parse_word(file_path: str) -> dict:
    """
    Parse a Word (.docx) file using Docling.

    Uses the same converter as PDF parsing, producing identical output shape.
    This means the rest of the pipeline treats PDF and Word identically.

    Args:
        file_path: Absolute or relative path to the .docx file.

    Returns:
        {
            'type': 'document',
            'source': filename,
            'format': 'docx',
            'content': markdown string,
            'metadata': { 'page_count': int, 'char_count': int }
        }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    converter = DocumentConverter()
    result = converter.convert(str(path))
    markdown_text = result.document.export_to_markdown()

    return {
        "type": "document",
        "source": path.name,
        "format": "docx",
        "content": markdown_text,
        "metadata": {
            "page_count": len(result.document.pages),
            "char_count": len(markdown_text),
        },
    }

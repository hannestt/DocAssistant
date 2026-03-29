from pathlib import Path
from docling.document_converter import DocumentConverter


def parse_pdf(file_path: str) -> dict:
    """
    Parse a PDF file using Docling.

    Docling uses a document AI model to understand page layout,
    so tables are preserved as markdown tables rather than broken text.

    Args:
        file_path: Absolute or relative path to the PDF file.

    Returns:
        {
            'type': 'document',
            'source': filename,
            'format': 'pdf',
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
        "format": "pdf",
        "content": markdown_text,
        "metadata": {
            "page_count": len(result.document.pages),
            "char_count": len(markdown_text),
        },
    }

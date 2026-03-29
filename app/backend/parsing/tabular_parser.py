from pathlib import Path
import pandas as pd


def parse_csv(file_path: str) -> dict:
    """
    Parse a CSV file into a DataFrame.

    Args:
        file_path: Absolute or relative path to the CSV file.

    Returns:
        {
            'type': 'tabular',
            'source': filename,
            'format': 'csv',
            'sheets': { 'Sheet1': DataFrame },
            'metadata': { 'sheet_count': 1, 'sheets': { 'Sheet1': { 'rows': int, 'columns': list } } }
        }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    df = pd.read_csv(path)

    return {
        "type": "tabular",
        "source": path.name,
        "format": "csv",
        "sheets": {"Sheet1": df},
        "metadata": {
            "sheet_count": 1,
            "sheets": {
                "Sheet1": {
                    "rows": len(df),
                    "columns": list(df.columns),
                }
            },
        },
    }


def parse_excel(file_path: str) -> dict:
    """
    Parse an Excel (.xlsx) file. All sheets are loaded.

    Args:
        file_path: Absolute or relative path to the .xlsx file.

    Returns:
        {
            'type': 'tabular',
            'source': filename,
            'format': 'xlsx',
            'sheets': { sheet_name: DataFrame, ... },
            'metadata': { 'sheet_count': int, 'sheets': { sheet_name: { 'rows': int, 'columns': list } } }
        }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    sheets: dict[str, pd.DataFrame] = pd.read_excel(
        path, sheet_name=None, engine="openpyxl"
    )

    sheet_metadata = {
        name: {"rows": len(df), "columns": list(df.columns)}
        for name, df in sheets.items()
    }

    return {
        "type": "tabular",
        "source": path.name,
        "format": "xlsx",
        "sheets": sheets,
        "metadata": {
            "sheet_count": len(sheets),
            "sheets": sheet_metadata,
        },
    }

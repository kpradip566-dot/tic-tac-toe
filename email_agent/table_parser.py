import logging
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)


def extract_tables_from_html(html: str) -> list[list[dict[str, str]]]:
    """Parse all HTML tables in the email body and return rows as dicts.

    Returns a list of tables, where each table is a list of row-dicts
    keyed by the header text (lowercased and stripped).
    """
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    all_results: list[list[dict[str, str]]] = []

    for table in tables:
        rows = table.find_all("tr")
        if len(rows) < 2:
            continue

        headers = [
            th.get_text(strip=True).lower()
            for th in rows[0].find_all(["th", "td"])
        ]
        if not headers:
            continue

        table_rows: list[dict[str, str]] = []
        for row in rows[1:]:
            cells = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(cells) != len(headers):
                log.warning(
                    "Skipping row with %d cells (expected %d)", len(cells), len(headers)
                )
                continue
            table_rows.append(dict(zip(headers, cells)))

        if table_rows:
            all_results.append(table_rows)

    log.info("Extracted %d table(s) from email body", len(all_results))
    return all_results


def filter_columns(
    rows: list[dict[str, str]], expected: list[str]
) -> list[dict[str, str]]:
    """Keep only the expected columns (if configured), preserving order."""
    if not expected:
        return rows
    return [{col: row.get(col, "") for col in expected} for row in rows]

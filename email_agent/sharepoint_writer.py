import logging

from .config import Config
from .graph_client import GraphClient

log = logging.getLogger(__name__)


def _get_drive_item_path(client: GraphClient, config: Config) -> str:
    """Build the Graph API path prefix for the target Excel file."""
    site = config.sharepoint_site
    file_path = config.excel_file_path.lstrip("/")
    site_resp = client.get(f"/sites/{site}")
    site_id = site_resp["id"]
    return f"/sites/{site_id}/drive/root:/{file_path}:"


def _get_item_id(client: GraphClient, config: Config) -> str:
    """Resolve the Excel file's drive item id."""
    path = _get_drive_item_path(client, config)
    resp = client.get(path)
    return resp["id"]


def _site_id(client: GraphClient, config: Config) -> str:
    site_resp = client.get(f"/sites/{config.sharepoint_site}")
    return site_resp["id"]


def append_rows(
    client: GraphClient,
    config: Config,
    rows: list[dict[str, str]],
):
    """Append candidate rows to the SharePoint Excel sheet."""
    if not rows:
        return

    site_id = _site_id(client, config)
    item_id = _get_item_id(client, config)
    sheet = config.excel_sheet_name

    if config.excel_table_name:
        path = (
            f"/sites/{site_id}/drive/items/{item_id}"
            f"/workbook/tables/{config.excel_table_name}/rows/add"
        )
    else:
        used_range = client.get(
            f"/sites/{site_id}/drive/items/{item_id}"
            f"/workbook/worksheets/{sheet}/usedRange"
        )
        last_row = used_range.get("rowCount", 1)
        col_count = len(next(iter(rows)).keys())
        col_letter = chr(ord("A") + col_count - 1)
        start_row = last_row + 1
        end_row = start_row + len(rows) - 1
        range_addr = f"A{start_row}:{col_letter}{end_row}"
        path = (
            f"/sites/{site_id}/drive/items/{item_id}"
            f"/workbook/worksheets/{sheet}/range(address='{range_addr}')"
        )

    headers = list(rows[0].keys())
    values = [[row.get(h, "") for h in headers] for row in rows]

    if config.excel_table_name:
        client.post(path, json={"values": values})
    else:
        client.patch(path, json={"values": values})

    log.info("Appended %d rows to SharePoint Excel", len(rows))

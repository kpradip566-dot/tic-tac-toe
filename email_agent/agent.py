import logging

from .auth import get_access_token
from .config import Config
from .graph_client import GraphClient
from .mail_reader import fetch_emails_from_dl, ensure_folder_exists, move_email
from .table_parser import extract_tables_from_html, filter_columns
from .sharepoint_writer import append_rows

log = logging.getLogger(__name__)


def run(config: Config | None = None):
    """Execute the full email-processing pipeline."""
    if config is None:
        config = Config.from_env()

    log.info("Authenticating with Microsoft Graph")
    token = get_access_token(config)
    client = GraphClient(token, config)

    log.info("Fetching emails from DL: %s", config.sender_dl)
    emails = fetch_emails_from_dl(client, config)
    if not emails:
        log.info("No new emails to process")
        return

    folder_id = ensure_folder_exists(client, config)
    total_candidates = 0

    for msg in emails:
        subject = msg.get("subject", "(no subject)")
        msg_id = msg["id"]
        body_html = msg.get("body", {}).get("content", "")
        log.info("Processing email: %s", subject)

        tables = extract_tables_from_html(body_html)
        for table_rows in tables:
            filtered = filter_columns(table_rows, config.expected_columns)
            if filtered:
                append_rows(client, config, filtered)
                total_candidates += len(filtered)

        move_email(client, config, msg_id, folder_id)

    log.info(
        "Done. Processed %d emails, appended %d candidate rows.",
        len(emails),
        total_candidates,
    )

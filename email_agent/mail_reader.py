import logging

from .config import Config
from .graph_client import GraphClient

log = logging.getLogger(__name__)


def fetch_emails_from_dl(client: GraphClient, config: Config) -> list[dict]:
    """Fetch unread emails from the configured sender DL."""
    user = config.mailbox_user
    sender = config.sender_dl
    path = f"/users/{user}/mailFolders/Inbox/messages"
    params = {
        "$filter": f"from/emailAddress/address eq '{sender}' and isRead eq false",
        "$select": "id,subject,body,from,receivedDateTime",
        "$orderby": "receivedDateTime desc",
        "$top": "50",
    }
    data = client.get(path, params=params)
    messages = data.get("value", [])
    log.info("Found %d unread emails from %s", len(messages), sender)
    return messages


def ensure_folder_exists(client: GraphClient, config: Config) -> str:
    """Return the folder id for the processed folder, creating it if needed."""
    user = config.mailbox_user
    folder_name = config.processed_folder

    path = f"/users/{user}/mailFolders"
    params = {"$filter": f"displayName eq '{folder_name}'"}
    data = client.get(path, params=params)
    folders = data.get("value", [])

    if folders:
        return folders[0]["id"]

    log.info("Creating mail folder '%s'", folder_name)
    result = client.post(path, json={"displayName": folder_name})
    return result["id"]


def move_email(client: GraphClient, config: Config, message_id: str, folder_id: str):
    """Move a single email to the destination folder."""
    user = config.mailbox_user
    path = f"/users/{user}/messages/{message_id}/move"
    client.post(path, json={"destinationId": folder_id})
    log.info("Moved message %s to processed folder", message_id)

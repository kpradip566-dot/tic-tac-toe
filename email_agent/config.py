import os
from dataclasses import dataclass, field


@dataclass
class Config:
    # Azure AD App Registration
    tenant_id: str = ""
    client_id: str = ""
    client_secret: str = ""

    # Target mailbox (user principal name, e.g. user@company.com)
    mailbox_user: str = ""

    # Distribution list sender address to filter emails by
    sender_dl: str = ""

    # Outlook folder name to move processed emails into
    processed_folder: str = "Processed"

    # SharePoint site and Excel file
    sharepoint_site: str = ""        # e.g. "contoso.sharepoint.com:/sites/HR"
    excel_file_path: str = ""        # e.g. "/Shared Documents/Candidates.xlsx"
    excel_sheet_name: str = "Sheet1"
    excel_table_name: str = ""       # leave empty to append to sheet directly

    # Graph API base
    graph_base: str = "https://graph.microsoft.com/v1.0"

    # Expected column headers in the email table (lowercase, stripped)
    expected_columns: list[str] = field(default_factory=list)

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            tenant_id=os.environ["AZURE_TENANT_ID"],
            client_id=os.environ["AZURE_CLIENT_ID"],
            client_secret=os.environ["AZURE_CLIENT_SECRET"],
            mailbox_user=os.environ["MAILBOX_USER"],
            sender_dl=os.environ["SENDER_DL"],
            processed_folder=os.environ.get("PROCESSED_FOLDER", "Processed"),
            sharepoint_site=os.environ["SHAREPOINT_SITE"],
            excel_file_path=os.environ["EXCEL_FILE_PATH"],
            excel_sheet_name=os.environ.get("EXCEL_SHEET_NAME", "Sheet1"),
            excel_table_name=os.environ.get("EXCEL_TABLE_NAME", ""),
            expected_columns=[
                c.strip()
                for c in os.environ.get("EXPECTED_COLUMNS", "").split(",")
                if c.strip()
            ],
        )

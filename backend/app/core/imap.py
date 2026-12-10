import imaplib
import re

from app.core.logging import get_logger

"""IMAP utility functions for connecting to mail servers and fetching folders."""

logger = get_logger(__name__)


def send_client_id(mail: imaplib.IMAP4_SSL) -> None:
    """Send IMAP client identity for providers that require RFC 2971 ID."""
    capabilities = {
        capability.decode("ascii", "ignore").upper()
        if isinstance(capability, bytes)
        else str(capability).upper()
        for capability in mail.capabilities
    }
    if "ID" not in capabilities:
        logger.debug("IMAP server does not advertise RFC 2971 ID, skipping")
        return
    
    imaplib.Commands.setdefault("ID", ("AUTH", "SELECTED"))
    try:
        mail._simple_command(
            "ID", '("name" "LetterFeed" "version" "0.4.0" "vendor" "LetterFeed")'
        )
    except Exception as e:
        logger.warning(f"Failed to send IMAP ID command: {e}")


def _test_imap_connection(server, username, password):
    """Test the IMAP connection with the given credentials."""
    logger.info(f"Testing IMAP connection to {server} for user {username}")
    try:
        mail = imaplib.IMAP4_SSL(server)
        mail.login(username, password)
        send_client_id(mail)
        mail.logout()
        logger.info("IMAP connection successful")
        return True, "Connection successful"
    except Exception as e:
        logger.error(f"IMAP connection failed: {e}")
        return False, str(e)


def get_folders(server, username, password):
    """Fetch a list of IMAP folders from the mail server."""
    logger.info(f"Fetching IMAP folders from {server} for user {username}")
    try:
        mail = imaplib.IMAP4_SSL(server)
        mail.login(username, password)
        send_client_id(mail)
        status, folders = mail.list()
        mail.logout()
        if status == "OK":
            folder_list = [
                folder.decode().split(' "/" ')[1].strip('"') for folder in folders
            ]
            logger.info(f"Found {len(folder_list)} folders")
            return folder_list
        logger.warning(f"Failed to list IMAP folders, status: {status}")
        return []
    except Exception as e:
        logger.error(f"Error fetching IMAP folders: {e}")
        return []


_NEEDS_QUOTING = re.compile(r'[\x00-\x1f\x7f (){%*"\\\]]')


def quote_mailbox(name: str) -> str:
    """Quote a mailbox name for IMAP commands when it contains special characters.

    Older Python 3.13 releases send mailbox arguments verbatim, so names with
    spaces break SELECT/COPY. Newer releases quote them but pass through
    arguments that are already quoted, so this is safe on both.
    """
    if name and not _NEEDS_QUOTING.search(name):
        return name
    escaped = name.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'

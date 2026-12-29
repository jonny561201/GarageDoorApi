import secrets

from werkzeug.exceptions import Unauthorized, Conflict

from svc.utilities.file_utils import get_api_key, save_api_key


def generate_api_key():
    if get_api_key() is not None:
        raise Conflict()
    api_key = secrets.token_hex(32)
    save_api_key(api_key)
    return api_key


def validate_api_key(api_key):
    valid_key = get_api_key()
    if valid_key is None or api_key is None or not secrets.compare_digest(api_key, valid_key):
        raise Unauthorized()

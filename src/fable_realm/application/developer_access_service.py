"""Restrict developer access to one account on a loopback-only installation."""


def is_local_installation(environment, server_address):
    return environment == "local" and server_address in ("127.0.0.1", "::1")


def developer_access_allowed(account_id, allowed_account_id, environment, server_address):
    """Match the server-verified account ID against local server configuration."""
    if not is_local_installation(environment, server_address):
        return False
    if not isinstance(account_id, str) or not account_id.strip():
        return False
    return account_id == allowed_account_id

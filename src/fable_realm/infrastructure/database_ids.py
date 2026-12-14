"""Convert legacy integer IDs and current text IDs at the database boundary."""


# ============================================================
# DATABASE IDENTIFIERS
# ============================================================

def restore_id(value):
    # Legacy integers have no leading zeroes. Keep padded identifiers as text.
    if isinstance(value, str) and value.isdecimal():
        if value == "0" or not value.startswith("0"):
            return int(value)
    return value


def optional_id(value):
    if value is None:
        return None
    return str(value)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    for original in (None, 0, 1, "001", "fbb4fe6a-d4da-4113-8476-efc2519d5a5f"):
        restored = restore_id(optional_id(original))
        print("Restored identifier:", restored)
        assert restored == original

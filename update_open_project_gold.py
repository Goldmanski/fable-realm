"""Apply the shared moving-gold button style to Open Project."""

from pathlib import Path

project = Path(r"C:\Users\nowic\Desktop\od_zera_do_ai\modul_bonusowy\fable-realm")
target = project / "src/fable_realm/ui/creative_studio_page.py"
original = target.read_bytes()
delete_target = b'        {"selector": ".st-key-creative_delete button", "variant": BUTTON_BLUEPRINT_RED},'
open_target = b'        {"selector": ".st-key-creative_open button", "variant": BUTTON_GOLD_MOVING},'
old_keys = b'"creative_open", "creative_read"'

if open_target in original and old_keys not in original:
    print("Open Project already uses the moving gold button.")
elif original.count(delete_target) != 1 or original.count(old_keys) != 1 or open_target in original:
    raise SystemExit("The file differs from the expected version; no changes were made.")
else:
    newline = b'\r\n' if b'\r\n' in original else b'\n'
    updated = original.replace(delete_target, delete_target + newline + open_target, 1)
    updated = updated.replace(old_keys, b'"creative_read"', 1)
    compile(updated, str(target), 'exec')
    if target.read_bytes() != original:
        raise SystemExit("The file changed during preparation; no changes were made.")
    target.write_bytes(updated)
    print("Open Project now uses the shared moving gold button.")

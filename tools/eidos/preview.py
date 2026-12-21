"""Display validated changes as a unified diff."""
from difflib import unified_diff


def diff_lines(raw):
    if not raw:
        return []
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    lines = text.split("\n")
    result = [line + "\n" for line in lines[:-1]]
    if lines[-1]:
        result.append(lines[-1])
    return result


def display_diff(rows, status):
    print("\nDiff")
    if status != "READY":
        if status == "ALREADY APPLIED":
            print("No changes to preview. All targets match the expected result.")
        else:
            print("Preview unavailable until the whole package passes validation.")
        return

    for row in rows:
        old = row.before
        new = row.after
        if new is None:
            continue
        action = "CREATE" if old is None else "MODIFY"
        print(f"\n{action} {row.path}")
        left = "/dev/null" if old is None else f"a/{row.path}"
        diff = unified_diff(diff_lines(old), diff_lines(new), fromfile=left, tofile=f"b/{row.path}", n=3)
        visible = False
        for line in diff:
            visible = True
            body = line.removesuffix("\n")
            # Leave indentation readable and escape terminal control characters.
            print("".join(
                char if char == "\t" or char.isprintable() else ascii(char)[1:-1]
                for char in body
            ))
            if not line.endswith("\n"):
                print(r"\ No newline at end of file")
        if not visible:
            print("No textual hunks. See file format and size in the validation report.")

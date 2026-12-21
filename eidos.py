"""Run EIDOS from the project root."""
import sys

sys.dont_write_bytecode = True

from tools.eidos.cli import main


if __name__ == "__main__":
    raise SystemExit(main())

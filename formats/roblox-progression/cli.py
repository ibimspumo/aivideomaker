"""Use the shared cast and renderer with this format's shot library."""

from pathlib import Path

import town


if __name__ == "__main__":
    town.main(template_dir=Path(__file__).resolve().parent)

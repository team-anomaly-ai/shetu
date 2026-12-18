# FILE:        backend/app/env_file.py
# PURPOSE:     Reads backend/.env (KEY=VALUE lines) into the process environment, so a developer's API key is
#              found without exporting it by hand.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  Nothing. Standard library only.
# USED BY:     backend/app/main.py (once, at import); backend/tests/test_env_file.py
# STATUS:      REAL
# SECURITY:    `.env` is git-ignored and holds secrets. This module never prints a value and never overrides
#              a variable that is already set, so a real environment (a host's settings, or the tests)
#              always wins over the file.
# AI NOTE:     No python-dotenv on purpose: AGENTS.md says do not add a dependency without agreement.

import os
from pathlib import Path

DEFAULT_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def load_env_file(path: Path = DEFAULT_ENV_FILE) -> int:
    """Set each KEY=VALUE from `path` that is not already in the environment. Returns how many were set.

    Blank lines, comments (#) and lines without "=" are skipped. Surrounding quotes are removed. A missing
    file is fine and returns 0.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return 0
    count = 0
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value
            count += 1
    return count

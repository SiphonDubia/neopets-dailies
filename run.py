"""Start the bot by running this file: the Run button in VS Code, double-click, or `python run.py`.

It does the same as `python -m neodailies` and accepts the same options
(for example `python run.py --list`). Don't run the files inside the
neodailies/ folder directly - they're parts of the program, not starting points.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))   # lets Python find the neodailies/ folder next to this file
os.chdir(HERE)                  # keeps the NEO/ progress folder here, wherever you run it from

from neodailies.cli import main  # noqa: E402 - must come after the path fix above

if __name__ == "__main__":
    raise SystemExit(main())

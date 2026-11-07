import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from subkit.main import main

main()
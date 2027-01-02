from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from core.app import GPAApp

if __name__ == "__main__":
    # GPA directory is exactly five parent levels below repository root.
    workspace = HERE.parents[4]
    print(GPAApp(workspace).run_cycle())

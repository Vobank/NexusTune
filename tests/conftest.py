import os
import sys
import tempfile

# core.util creates %LOCALAPPDATA%\Kremen on import: point it at a temp dir
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(prefix="kremen-test-")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

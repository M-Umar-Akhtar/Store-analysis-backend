import subprocess
import json
import sys
import os

ANALYTICS_SCRIPT = os.path.abspath("analytics/main.py")

def run_analytics_subprocess(video_path: str,floor_path: str,store_id: int):
    python_executable = sys.executable
    result = subprocess.run(
        [python_executable, ANALYTICS_SCRIPT, video_path,floor_path,str(store_id)],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    # Take the last line, assuming JSON is printed last
    last_line = result.stdout.strip().splitlines()[-1]
    return json.loads(last_line)

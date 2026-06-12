import subprocess
import sys
import os

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))
main_py = os.path.join(script_dir, 'main.py')
python_exe = r"C:\Users\Priyanka Rathod\Desktop\PythonProject1\.venv\Scripts\python.exe"

# Hide the console window completely
startupinfo = subprocess.STARTUPINFO()
startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
startupinfo.wShowWindow = subprocess.SW_HIDE

# Launch the main application as a separate process without showing any console
# Redirect all output to DEVNULL to prevent any browser opening
process = subprocess.Popen(
    [python_exe, main_py],
    cwd=script_dir,
    startupinfo=startupinfo,
    creationflags=subprocess.CREATE_NO_WINDOW,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    stdin=subprocess.DEVNULL
)

import PyInstaller.__main__
import os

# Ensure the static folder exists
os.makedirs('static', exist_ok=True)

PyInstaller.__main__.run([
    'main.py',
    '--onefile',
    '--windowed',
    '--icon=NONE',
    '--name=CyberDefenseApp',
    '--add-data=templates;templates',
    '--add-data=static;static'
])

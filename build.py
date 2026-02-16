import PyInstaller.__main__
import os

if not os.path.exists('screenshot_tool.ico'):
    print("Creating icon...")
    os.system('python create_icon.py')

print("Starting packaging...")

PyInstaller.__main__.run([
    'screenshot_tool.py',
    '--name=screenshot_tool',
    '--windowed',
    '--onefile',
    '--icon=screenshot_tool.ico',
    '--add-data=screenshot_tool.ico;.',
    '--clean',
])

print("Packaging completed! Executable file is in the dist folder")

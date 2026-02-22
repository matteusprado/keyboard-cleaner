from setuptools import setup

APP = ["cleaner.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": True,
    "plist": {
        "LSUIElement": False,  # Set to True if you want it to run only in the menu bar
        "NSAccessibilityUsageDescription": "This app needs to intercept keyboard events to block them during cleaning.",
    },
    "packages": ["Quartz", "tkinter"],
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)

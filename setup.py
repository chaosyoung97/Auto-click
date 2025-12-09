#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
py2app setup script for Auto-Click application
"""

from setuptools import setup

APP = ['auto_click.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': False,
    'iconfile': 'icon.icns',
    'plist': {
        'CFBundleName': '自动点击工具',
        'CFBundleDisplayName': '自动点击工具',
        'CFBundleGetInfoString': "自动点击工具 - 精确的屏幕自动点击应用",
        'CFBundleIdentifier': "com.chaos.autoclick",
        'CFBundleVersion': "1.0.0",
        'CFBundleShortVersionString': "1.0.0",
        'NSHumanReadableCopyright': "Copyright © 2025, All Rights Reserved"
    },
    'packages': ['tkinter', 'logging', 'datetime', 'typing', 'threading', 'json', 'subprocess'],
    'includes': ['click_executor', 'task_manager', 'coordinate_picker'],
}

setup(
    name='AutoClick',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)

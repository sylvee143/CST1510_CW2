@echo off
py load_data.py
if errorlevel 1 python load_data.py
pause
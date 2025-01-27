@echo off
echo Deleting __pycache__ folders...
for /d /r %%i in (*__pycache__*) do rd /s /q "%%i"
echo Delete completed
pause


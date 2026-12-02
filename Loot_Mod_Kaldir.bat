@echo off
cd /d "%~dp0"
net session >nul 2>&1 || (powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs" & exit /b)
where py >nul 2>&1 && (py -3 dltb_loot_ikon.py kaldir) || (python dltb_loot_ikon.py kaldir)
pause

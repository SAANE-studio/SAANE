@echo off
setlocal
cd /d "%~dp0"
if not exist "hugo.toml" if exist "saane-hugo\hugo.toml" cd /d "saane-hugo"
title SAANE - Obsidian Sync and Preview
if not exist "scripts\preview_saane.py" (
  echo ERROR: Folder proyek saane-hugo tidak ditemukan.
  pause
  exit /b 1
)
where hugo >nul 2>nul
if errorlevel 1 (
  echo ERROR: Hugo tidak ditemukan.
  pause
  exit /b 1
)
where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python 3.10+ dan PyYAML diperlukan.
  pause
  exit /b 1
)
echo SAANE Preview - satu terminal untuk Research dan Projects.
echo Simpan catatan Obsidian untuk memperbarui preview.
echo Biarkan terminal ini terbuka. Ctrl+C untuk berhenti.
python -u "scripts\preview_saane.py"
echo.
echo Proses launcher selesai. Baca pesan di atas sebelum menutup jendela.
pause
endlocal

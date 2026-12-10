@echo off
setlocal
rem Solar Designer {VERSION}: copies the app to D:\solarpower and removes the previous version.
rem Prices, settings and quotes are saved in the browser, not in these files, so they stay.
rem Another folder: install.bat "E:\some folder"
set "VER={VERSION}"
set "DEST=D:\solarpower"
if not "%~1"=="" set "DEST=%~1"
set "SRC=%~dp0"
title Solar Designer %VER%
echo.
echo   Solar Designer %VER%
echo   Installing to %DEST%
echo.

if not exist "%SRC%solar-designer.html" (
  echo   solar-designer.html is not next to install.bat.
  echo   Extract the zip first, then run install.bat from the extracted folder.
  goto end
)
if /i "%SRC%"=="%DEST%\" (
  echo   This copy is already in %DEST%.
  goto open
)
if not exist "%DEST%\" mkdir "%DEST%" 2>nul
if not exist "%DEST%\" (
  echo   Could not create %DEST%. Check that the drive exists.
  goto end
)

rem the previous version: only the app's own files; backups and anything else stay
for %%D in ("%DEST%\solar-designer" "%DEST%\solar-designer-offline\solar-designer" "%DEST%\solar-designer-offline") do (
  if exist "%%~D\solar-designer.html" del /q "%%~D\solar-designer.html"
  if exist "%%~D\README.txt" del /q "%%~D\README.txt"
  rd "%%~D" 2>nul
)
if exist "%DEST%\solar-designer-offline.zip" del /q "%DEST%\solar-designer-offline.zip"

copy /y "%SRC%solar-designer.html" "%DEST%\solar-designer.html" >nul || goto failed
copy /y "%SRC%README.txt" "%DEST%\README.txt" >nul || goto failed
copy /y "%SRC%THIRD-PARTY-NOTICES.txt" "%DEST%\THIRD-PARTY-NOTICES.txt" >nul || goto failed
echo   Done: version %VER% is in %DEST%
echo   Saved prices, settings and quotes stay; they are kept in the browser.

:open
start "" "%DEST%\solar-designer.html"
goto end

:failed
echo   Copying failed. Run install.bat again; if it keeps failing, copy solar-designer.html to %DEST% by hand.

:end
echo.
pause

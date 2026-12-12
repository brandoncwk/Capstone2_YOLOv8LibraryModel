@echo off
setlocal enabledelayedexpansion

set "folderPath=C:\Users\brand\OneDrive\Desktop\Semester 9\Capstone 2\captured_images"

cd /d "%folderPath%"
for %%f in (*) do (
    set "file=%%~nxf"
    set /a "rand=!random! %% 10000"
    ren "%%f" "!rand!_!file!"
)

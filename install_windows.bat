@echo off
setlocal enabledelayedexpansion

echo ==============================================
echo AI/ML API ComfyUI Nodes Installation (Windows)
echo ==============================================

set "COMFY_DIR=%USERPROFILE%\ComfyUI"
if not "%~1"=="" (
    set "COMFY_DIR=%~1"
)

if not exist "%COMFY_DIR%\custom_nodes" (
    echo Custom nodes directory not found under %COMFY_DIR%.
    echo Pass your ComfyUI directory as the first argument, for example:
    echo     install_windows.bat "D:\Apps\ComfyUI"
    goto :eof
)

set "TARGET_DIR=%COMFY_DIR%\custom_nodes\aimlapi_nodes"
if not exist "%TARGET_DIR%" (
    mkdir "%TARGET_DIR%"
)

echo Copying node files to %TARGET_DIR%
for %%F in (__init__.py aimlapi_node_registry.py aimlapi_shared.py ^
            aimlapi_image_generator.py aimlapi_image_editor.py ^
            aimlapi_video_generator.py aimlapi_video_with_audio.py ^
            aimlapi_video_first_last.py) do (
    copy /Y "%%F" "%TARGET_DIR%" >nul
)
for %%F in (README.md AGENTS.md requirements.txt example_workflow.json) do (
    if exist "%%F" copy /Y "%%F" "%TARGET_DIR%" >nul
)

echo.
set "PYTHON_CMD=%COMFY_DIR%\.venv\Scripts\python.exe"
if not exist "%PYTHON_CMD%" (
    set "PYTHON_CMD=%COMFY_DIR%\venv\Scripts\python.exe"
)

if exist "%PYTHON_CMD%" (
    echo Installing dependencies with %PYTHON_CMD%
    where uv >nul 2>nul
    if %errorlevel%==0 (
        pushd "%COMFY_DIR%"
        uv pip install --python "%PYTHON_CMD%" requests pillow numpy torch
        if not %errorlevel%==0 (
            echo uv installation failed, falling back to pip
            "%PYTHON_CMD%" -m pip install requests pillow numpy torch
        )
        popd
    ) else (
        "%PYTHON_CMD%" -m pip install requests pillow numpy torch
    )
) else (
    echo Could not locate the ComfyUI virtual environment. Install dependencies manually.
)

echo.
echo Installation complete. Restart ComfyUI and look for the AI/ML API nodes.
endlocal

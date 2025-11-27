@echo off
REM LLM-Local 启动脚本 (Windows)

setlocal enabledelayedexpansion

echo.
echo 🤖 LLM-Local 启动器
echo ====================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python。请先安装 Python 3.9 或更高版本。
    exit /b 1
)

echo ✅ 找到 Python
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo    版本: %PYTHON_VERSION%

REM 检查虚拟环境
if not exist "venv" (
    echo ⚠️  未找到虚拟环境
    echo ℹ️  正在创建虚拟环境...
    python -m venv venv
    echo ✅ 虚拟环境创建成功
) else (
    echo ✅ 找到虚拟环境
)

REM 激活虚拟环境
call venv\Scripts\activate.bat
echo ✅ 虚拟环境已激活

REM 检测平台
echo ℹ️  检测硬件平台...
nvidia-smi >nul 2>&1
if errorlevel 1 (
    set PLATFORM=cpu
    echo ℹ️  未检测到 NVIDIA GPU，将使用 CPU
) else (
    set PLATFORM=cuda
    echo ℹ️  检测到 NVIDIA GPU
)

REM 检查依赖
echo ℹ️  检查依赖...
python -c "import torch" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  未安装推理引擎
    echo ℹ️  正在安装依赖...
    
    if "%PLATFORM%"=="cuda" (
        echo ℹ️  安装 CUDA 依赖...
        pip install torch --index-url https://download.pytorch.org/whl/cu118
        pip install -r requirements-cuda.txt
    ) else (
        echo ℹ️  安装基础依赖...
        pip install -r requirements.txt
    )
    
    echo ✅ 依赖安装完成
) else (
    echo ✅ 依赖已安装
)

echo.
echo ✅ 环境准备完成!
echo.
echo ℹ️  正在启动应用...
echo.

REM 启动应用
python main.py %*

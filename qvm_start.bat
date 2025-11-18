@echo off
setlocal enabledelayedexpansion

:: ===================== CONFIG =====================
:: Change this if you want a different env name
set "ENV_NAME=pyquil_env"

:: Optional: specific Python version for the env (blank = default)
set "PY_VER=3.10"

echo.
echo ================== PYQUIL PROJECT SETUP ==================
echo Project directory: %~dp0
echo Conda env name   : %ENV_NAME%
echo.

:: ===================== CHECK: CONDA =====================
echo [*] Checking for Conda...
where conda >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Conda was not found in PATH.
    echo         Make sure Anaconda/Miniconda is installed and "conda" works in a normal cmd.
    goto :end
)
echo [OK] Conda found.

:: ===================== CREATE/UPDATE ENV =====================
echo.
echo [*] Checking if environment "%ENV_NAME%" exists...

call conda env list | findstr /I "\b%ENV_NAME%\b" >nul 2>&1
if errorlevel 1 (
    echo [!] Env not found. Creating new env "%ENV_NAME%"...
    if defined PY_VER (
        call conda create -y -n %ENV_NAME% python=%PY_VER%
    ) else (
        call conda create -y -n %ENV_NAME%
    )
    if errorlevel 1 (
        echo [ERROR] Failed to create conda env "%ENV_NAME%".
        goto :end
    )
) else (
    echo [OK] Env "%ENV_NAME%" already exists.
)

:: ===================== ACTIVATE ENV =====================
echo.
echo [*] Activating env "%ENV_NAME%"...
call conda activate %ENV_NAME%
if errorlevel 1 (
    echo [ERROR] Failed to activate env "%ENV_NAME%".
    goto :end
)
echo [OK] Env activated.

:: ===================== INSTALL / CHECK PYQUIL =====================
echo.
echo [*] Ensuring pyquil is installed...
python -c "import pyquil" >nul 2>&1
if errorlevel 1 (
    echo [!] pyquil not detected, installing via conda-forge...
    call conda install -y -c conda-forge pyquil
    if errorlevel 1 (
        echo [ERROR] Failed to install pyquil.
        goto :end
    )
) else (
    echo [OK] pyquil already installed.
)

echo [*] Checking pyquil version...
python -c "import pyquil, sys; print('pyquil', pyquil.__version__)" 2>nul
if errorlevel 1 (
    echo [ERROR] pyquil import failed even after install.
    goto :end
)

:: ===================== CHECK: quilc & qvm =====================
echo.
echo [*] Checking for quilc...
where quilc >nul 2>&1
if errorlevel 1 (
    echo [ERROR] quilc not found.
    echo         Make sure the Rigetti Forest SDK is installed and quilc is in PATH.
    goto :end
)
for /f "delims=" %%V in ('quilc --version 2^>nul') do set "QUILC_VER=%%V"
echo [OK] quilc found: !QUILC_VER!

echo.
echo [*] Checking for qvm...
where qvm >nul 2>&1
if errorlevel 1 (
    echo [ERROR] qvm not found.
    echo         Make sure the Rigetti Forest SDK is installed and qvm is in PATH.
    goto :end
)
for /f "delims=" %%V in ('qvm --version 2^>nul') do set "QVM_VER=%%V"
echo [OK] qvm found: !QVM_VER!

:: ===================== START quilc & qvm =====================
echo.
echo [*] Starting quilc compiler server in a new window...
start "quilc" cmd /k "quilc -P -S"

echo [*] Starting qvm server in a new window...
start "qvm" cmd /k "qvm -S"

:: ===================== RUN TEST FILE =====================
echo.
echo [*] Running environment test (pytest.py)...
pushd "%~dp0"
if exist "pytest.py" (
    python pytest.py
    if errorlevel 1 (
        echo [WARNING] pytest.py reported an error. Check the output above.
    ) else (
        echo [OK] pytest.py completed successfully.
    )
) else (
    echo [INFO] pytest.py not found, skipping test.
)
popd

echo.
echo ================== SETUP COMPLETE ==================
echo Conda env   : %ENV_NAME%
echo pyquil      : OK
echo quilc/qvm   : OK (servers started in separate windows)
echo.
e

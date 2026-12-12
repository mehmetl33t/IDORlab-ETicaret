@echo off
chcp 65001 >nul
title TeknoSepet - OWASP A01 IDOR Egitim Laboratuvari
cd /d "%~dp0"

echo ========================================================
echo   TeknoSepet - OWASP A01 IDOR Egitim Laboratuvari
echo ========================================================
echo.

where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo [HATA] Bilgisayarinizda Docker bulunamadi!
    echo Lutfen Docker Desktop kurun: https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)

docker info >nul 2>nul
if %errorlevel% neq 0 (
    if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" (
        echo [i] Docker Desktop kapali, otomatik baslatiliyor...
        start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
        for /l %%i in (1,1,30) do (
            timeout /t 2 /nobreak >nul
            docker info >nul 2>nul && goto docker_ready
        )
    )
)

:docker_ready
docker info >nul 2>nul
if %errorlevel% neq 0 (
    echo [HATA] Docker Desktop acik degil veya hazir olmadi!
    echo Lutfen Docker Desktop uygulamasini acip hazir olmasini bekleyin.
    echo.
    pause
    exit /b 1
)

docker compose version >nul 2>nul
if %errorlevel% equ 0 (
    set "COMPOSE_CMD=docker compose"
) else (
    where docker-compose >nul 2>nul
    if %errorlevel% equ 0 (
        set "COMPOSE_CMD=docker-compose"
    ) else (
        echo [HATA] Docker Compose bulunamadi! Lutfen Docker Desktop'i guncelleyin.
        echo.
        pause
        exit /b 1
    )
)

echo [1/2] Konteyner olusturuluyor ve baslatiliyor...
%COMPOSE_CMD% up -d --build
if %errorlevel% neq 0 (
    echo.
    echo [HATA] Konteyner baslatilamadi! 8081 portu baska bir uygulama tarafindan kullaniliyor olabilir.
    echo.
    pause
    exit /b 1
)

echo [2/2] Uygulamanin hazir olmasi bekleniyor...
powershell -NoProfile -Command "$ok = $false; for ($i = 0; $i -lt 30; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8081/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { $ok = $true; break } } catch {}; Start-Sleep -Seconds 1 }; if (-not $ok) { exit 1 }"
if %errorlevel% neq 0 (
    echo [UYARI] Servis 30 saniye icinde yanit vermedi. Tarayici aciliyor, birazdan sayfayi yenileyebilirsiniz.
)

echo.
echo [+] TeknoSepet hazir: http://localhost:8081
echo [i] Durdurmak icin: %COMPOSE_CMD% down
echo.
start "" "http://localhost:8081"
pause

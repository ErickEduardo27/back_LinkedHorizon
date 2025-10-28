@echo off
echo Instalando Redis para Windows...

REM Descargar Redis para Windows
echo Descargando Redis...
curl -L -o redis.zip https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.zip

REM Extraer Redis
echo Extrayendo Redis...
powershell -command "Expand-Archive -Path redis.zip -DestinationPath redis -Force"

REM Mover a directorio de programas
echo Instalando Redis...
move redis\Redis-x64-3.0.504 redis-server

REM Limpiar archivos temporales
del redis.zip
rmdir /s /q redis

echo.
echo ✅ Redis instalado correctamente!
echo.
echo Para ejecutar Redis:
echo   cd redis-server
echo   redis-server.exe
echo.
echo O ejecutar en segundo plano:
echo   start redis-server.exe
echo.
pause

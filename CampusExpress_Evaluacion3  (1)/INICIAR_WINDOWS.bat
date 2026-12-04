@echo off
cd /d "%~dp0"
where java >nul 2>&1
if errorlevel 1 (
  echo Instala Java JDK 21 y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
echo Campus Express: http://localhost:8080
echo Abre esa direccion en Chrome o Edge cuando el servidor este listo.
java CampusExpress.java
pause

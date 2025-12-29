@echo off
REM Script de configuracion para Windows PowerShell
REM Ejecuta esto desde PowerShell como: .\setup.bat

echo Configurando proyecto GEOJSON Ecuador...
echo.

REM Verificar Python
echo ^✓ Verificando Python...
python --version

REM Crear entorno virtual (opcional pero recomendado)
echo.
echo ^✓ Creando entorno virtual...
python -m venv venv

REM Activar entorno virtual
echo.
echo ^✓ Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo.
echo ^✓ Instalando dependencias...
pip install --upgrade pip
pip install geopandas pandas shapely fiona openpyxl

echo.
echo ^✓ ¡Configuracion completada!
echo.
echo Proximos pasos:
echo   1. Navega a la carpeta: cd Program
echo   2. Ejecuta: python viewCapas.py
echo   3. Luego: python Extracion.py
echo   4. Finalmente: python main.py
pause

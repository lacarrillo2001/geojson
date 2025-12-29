#!/bin/bash
# Script de configuración para Linux/Mac
# En Windows, ejecuta estos comandos manualmente en PowerShell

echo "🔧 Configurando proyecto GEOJSON Ecuador..."
echo ""

# Verificar Python
echo "✅ Verificando Python..."
python3 --version

# Crear entorno virtual (opcional pero recomendado)
echo ""
echo "📦 Creando entorno virtual..."
python3 -m venv venv

# Activar entorno virtual
echo "🔌 Activando entorno virtual..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # Linux/Mac
    source venv/bin/activate
fi

# Instalar dependencias
echo "📥 Instalando dependencias..."
pip install --upgrade pip
pip install geopandas pandas shapely fiona openpyxl

echo ""
echo "✅ ¡Configuración completada!"
echo ""
echo "Próximos pasos:"
echo "  1. Navega a la carpeta: cd GEOJSONP"
echo "  2. Ejecuta: python Program/viewCapas.py"
echo "  3. Luego: python Program/Extracion.py"
echo "  4. Finalmente: python Program/main.py"

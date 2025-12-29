# 🌍 Proyecto GEOJSON Ecuador

Este proyecto procesa archivos GeoJSON con polígonos de ciudades ecuatorianas. Las rutas están configuradas de forma relativa, por lo que **cualquiera puede descargarlo y ejecutarlo sin cambiar nada**.

## 📁 Estructura del Proyecto

```
GEOJSONP/
├── Program/
│   ├── Extracion.py              # Extrae datos del .gpkg
│   ├── main.py                   # Genera ciudades filtradas
│   ├── geoson.py                 # Filtra por CSV (simple)
│   ├── geosonDivi.py             # Filtra por CSV (avanzado)
│   ├── viewCapas.py              # Visualiza capas del .gpkg
│   ├── geojson.csv               # CSV con lista de ciudades
│   ├── MARCO_GEOESTADISTICO/     # Carpeta con datos
│   │   └── BNCPV22.gpkg          # Base de datos geográfica
│   └── cache/                    # Caché de procesamiento
├── GeooJSON/                     # Archivos GeoJSON por ciudad
│   ├── Quito.geojson
│   ├── Cuenca/
│   │   ├── Cuenca.geojson
│   │   └── Cuenca.txt
│   └── Guayaquil/
│       ├── GUAYAQUIL.geojson
│       └── Guayaquil.txt
└── ciudades_ecuador_poligonos_OFICIALES.geojson  # Archivo maestro
```

## ✅ Requisitos

- **Python 3.8+**
- Librerías necesarias:
  ```bash
  pip install geopandas pandas shapely fiona openpyxl
  ```

## 🚀 Instalación Rápida

1. **Clona o descarga el proyecto**:
   ```bash
   git clone <tu-repositorio>
   cd GEOJSONP
   ```

2. **Instala las dependencias** (solo primera vez):
   ```bash
   pip install geopandas pandas shapely fiona openpyxl
   ```

## 📋 Scripts Disponibles

### 1️⃣ **viewCapas.py** - Ver capas disponibles
Visualiza todas las capas dentro del archivo `.gpkg`:
```bash
python Program/viewCapas.py
```

**Salida esperada**: Lista de capas disponibles en `BNCPV22.gpkg`

---

### 2️⃣ **Extracion.py** - Extraer datos del GeoPackage
Extrae una capa específica del `.gpkg` y la convierte a GeoJSON:
```bash
python Program/Extracion.py
```

**Configurable en el script**:
- `nombre_de_la_capa`: Nombre de la capa a extraer (ej: `'aream_a'`)
- **Salida**: `ciudades_ecuador_poligonos_OFICIALES.geojson`

---

### 3️⃣ **main.py** - Filtrar por CSV (Recomendado)
Filtra ciudades según un archivo CSV usando rutas relativas:
```bash
python Program/main.py
```

**Requisitos**:
- `ciudades_ecuador_poligonos_OFICIALES.geojson` (salida de `Extracion.py`)
- `geojson.csv` (lista de ciudades a filtrar)

**Salida**: Carpeta `ciudades/` con:
- `unidas/TODAS_ciudades_filtradas.geojson`
- `solas/` (cada ciudad en su archivo)

---

### 4️⃣ **geoson.py** - Filtrar simple
Versión simplificada para filtrado básico:
```bash
python Program/geoson.py
```

**Salida**: `mis_ciudades_filtradas.geojson`

---

### 5️⃣ **geosonDivi.py** - Filtrar avanzado
Filtrado con cálculo de centroides y reportes:
```bash
python Program/geosonDivi.py
```

**Salida**: Carpeta `ciudadesFil/` con:
- `unidas/` - Ciudades filtradas
- `solas/` - Cada ciudad separada
- `reportes/` - Reportes Excel y CSV

---

## 🔧 Configuración Automática

Todos los scripts usan **rutas relativas** basadas en `pathlib.Path`, por lo que:

✅ **No necesitas cambiar rutas manualmente**  
✅ **Funciona en cualquier carpeta local**  
✅ **Compatible con Windows, Mac y Linux**

Las rutas se configuran automáticamente así:
```python
script_dir = Path(__file__).resolve().parent
ruta_archivo = script_dir / 'MARCO_GEOESTADISTICO' / 'BNCPV22.gpkg'
```

## 📝 Archivo CSV (geojson.csv)

Formato esperado:
```
Ciudad;Provincia;Otros campos...
Quito;Pichincha;...
Cuenca;Azuay;...
Guayaquil;Guayas;...
```

**Separador**: `;` (punto y coma)  
**Encoding**: `latin1` (ISO-8859-1)

## 🐛 Solución de Problemas

### Error: "File not found"
- Verifica que los archivos estén en el lugar correcto
- Usa `viewCapas.py` para diagnosticar

### Error: "Column not found"
- Verifica el nombre de la columna en `geojson.csv`
- Ajusta `columna_csv` en el script

### Error: "No coincidences found"
- Verifica que los nombres en el CSV coincidan exactamente con los del GeoJSON
- Prueba con `main.py` que normaliza automáticamente

## 📊 Visualizar Resultados

Los archivos GeoJSON generados se pueden visualizar en:
- 🌐 [geojson.io](https://geojson.io)
- 🗺️ [Leaflet](https://leafletjs.com)
- 📍 Google Maps (importa archivos KML convertidos)

## 📄 Licencia

[Especifica la licencia de tu proyecto]

## 👨‍💻 Autor

[Tu nombre/organización]

---

**¿Preguntas?** Revisa los scripts, tienen comentarios detallados en español.

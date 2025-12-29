# 🚀 Guía Rápida - GEOJSON Ecuador

## ⚡ Para empezar (Windows)

### 1. Instalar dependencias (solo primera vez)
Abre PowerShell en la carpeta del proyecto y ejecuta:
```powershell
pip install -r requirements.txt
```

O instala manualmente:
```powershell
pip install geopandas pandas shapely fiona openpyxl
```

### 2. Ejecutar los scripts en orden

#### Paso 1: Ver capas disponibles
```powershell
cd Program
python viewCapas.py
```
Esto muestra todas las capas dentro de `BNCPV22.gpkg`

#### Paso 2: Extraer datos (genera archivo maestro)
```powershell
python Extracion.py
```
**Genera**: `ciudades_ecuador_poligonos_OFICIALES.geojson`

#### Paso 3: Filtrar ciudades (lo más importante)
```powershell
python main.py
```
**Requiere**: `geojson.csv` con lista de ciudades  
**Genera**: Carpeta `ciudades/` con archivos filtrados

---

## 📂 Estructura después de ejecutar

```
Program/
├── ciudades_ecuador_poligonos_OFICIALES.geojson    ← Se crea automáticamente
├── ciudades/                                        ← Se crea automáticamente
│   ├── unidas/
│   │   └── TODAS_ciudades_filtradas.geojson
│   └── solas/
│       ├── Quito.geojson
│       ├── Cuenca.geojson
│       └── ... (una ciudad por archivo)
├── ciudadesFil/                                     ← Si usas geosonDivi.py
│   ├── unidas/
│   ├── solas/
│   └── reportes/
└── ... (archivos originales)
```

---

## ❓ Errores comunes

### ❌ "ModuleNotFoundError: No module named 'geopandas'"
**Solución**: Instala primero las dependencias:
```powershell
pip install -r requirements.txt
```

### ❌ "FileNotFoundError: ciudades_ecuador_poligonos_OFICIALES.geojson"
**Solución**: Ejecuta primero `Extracion.py`

### ❌ "No coincidences found"
**Solución**: 
- Verifica que los nombres en `geojson.csv` coincidan exactamente
- Intenta con `main.py` que normaliza automáticamente mayúsculas/minúsculas

---

## 🎯 Flujo de trabajo completo

```
1. Abre PowerShell en Program/
   └─→ python viewCapas.py

2. Verifica la capa que necesitas
   └─→ python Extracion.py

3. Se genera ciudades_ecuador_poligonos_OFICIALES.geojson
   └─→ python main.py

4. Se filtra según geojson.csv
   └─→ Archivos .geojson en carpeta ciudades/

5. Visualiza en geojson.io
```

---

## 🌐 Ver los resultados

1. Descarga los archivos `.geojson` generados
2. Abre https://geojson.io
3. Arrastra el archivo `.geojson` o copia/pega el contenido
4. ¡Visualiza el mapa!

---

## 📋 Configuración del CSV

El archivo `geojson.csv` debe tener este formato:
```
Ciudad;Provincia;OtrosCampos
Quito;Pichincha;valor1
Cuenca;Azuay;valor2
Guayaquil;Guayas;valor3
```

**Importante**:
- Separador: `;` (punto y coma)
- Columna "Ciudad" con nombres de ciudades
- Encoding: UTF-8 o Latin1

---

## 💡 Tips

- ✅ Los scripts usan rutas relativas = funciona en cualquier PC
- ✅ Usa `main.py` para mejor control y reportes
- ✅ Usa `geosonDivi.py` para análisis avanzado con centroides
- ✅ Los archivos se guardan automáticamente donde corresponde

¡Listo! 🎉 Ahora sí puedes compartir el proyecto sin preocuparte por rutas.

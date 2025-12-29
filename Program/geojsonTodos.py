import geopandas as gpd
import sys
import os
from pathlib import Path
import json
import pandas as pd
import unicodedata
from shapely.geometry import mapping

# --- 1. CONFIGURACIÓN DE RUTAS ---
# Ruta del script (carpeta donde está este archivo)
script_dir = Path(__file__).resolve().parent

# El GeoJSON original con TODAS las ciudades (buscado dentro de la carpeta del script)
ruta_geojson_oficial = script_dir / 'ciudades_ecuador_poligonos_OFICIALES.geojson'

# --- 2. RUTAS DE SALIDA (relativas al directorio del script) ---
ruta_carpeta_unidas = script_dir.parent / 'ciudades' / 'unidas'
ruta_carpeta_solas = script_dir.parent / 'ciudades' / 'solas'
nombre_archivo_unidas = 'TODAS_ciudades_filtradas.geojson' # Renombrado para claridad
ruta_completa_unidas = ruta_carpeta_unidas / nombre_archivo_unidas

# --- 3. CONFIGURA LA COLUMNA DE NOMBRE ---
# ¡IMPORTANTE! 
# Cambia esto por el nombre de la columna en tu GeoJSON que tiene el nombre de la ciudad
# (Basado en tus scripts anteriores, probablemente es 'nom_aman')
columna_nombre_ciudad = 'nom_aman' 

try:
    # --- 4. CARGAR EL ARCHIVO GEOJSON ---
    print(f"Cargando TODOS los polígonos desde: {ruta_geojson_oficial}...")
    # Verificar existencia del archivo antes de intentar cargarlo
    if not Path(ruta_geojson_oficial).exists():
        print(f"❌ ERROR: No se encontró el archivo GeoJSON en (ruta esperada): {ruta_geojson_oficial}")
        print(f"   Asegúrate de que '{ruta_geojson_oficial.name}' esté en: {script_dir}")
        sys.exit()

    gdf_todas_ciudades = gpd.read_file(str(ruta_geojson_oficial))
    print(f"Se encontraron {len(gdf_todas_ciudades)} polígonos en total.")

    # --- FILTRAR POR CSV (si existe) ---
    csv_path = script_dir / 'geojson.csv'
    if csv_path.exists():
        try:
            # CSV usa ';' como separador en tu archivo
            try:
                df_csv = pd.read_csv(str(csv_path), sep=';', encoding='utf-8', engine='python')
            except UnicodeDecodeError:
                # intentar con latin-1/cp1252 si utf-8 falla
                df_csv = pd.read_csv(str(csv_path), sep=';', encoding='latin-1', engine='python')
            # Buscar columna con nombres de ciudad — preferimos 'Ciudad', si no usamos la segunda columna
            if 'Ciudad' in df_csv.columns:
                csv_ciudades = df_csv['Ciudad'].dropna().astype(str).tolist()
            else:
                # toma la segunda columna si existe
                cols = list(df_csv.columns)
                if len(cols) >= 2:
                    csv_ciudades = df_csv[cols[1]].dropna().astype(str).tolist()
                else:
                    csv_ciudades = df_csv.iloc[:,0].dropna().astype(str).tolist()

            def normalize_name(s: str) -> str:
                s = str(s).upper().strip()
                # eliminar acentos
                s = unicodedata.normalize('NFD', s)
                s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
                # eliminar paréntesis y su contenido
                import re
                s = re.sub(r"\(.*?\)", "", s)
                # quitar caracteres no alfanuméricos excepto espacios
                s = re.sub(r"[^A-Z0-9 ]+", " ", s)
                s = ' '.join(s.split())
                return s

            csv_set = set(normalize_name(x) for x in csv_ciudades)

            # Normalizar nombres en el geopackage antes de filtrar
            gdf_todas_ciudades['_nombre_norm'] = gdf_todas_ciudades[columna_nombre_ciudad].astype(str).apply(normalize_name)
            gdf_filtrado = gdf_todas_ciudades[gdf_todas_ciudades['_nombre_norm'].isin(csv_set)].copy()
            print(f"Filtrado: {len(gdf_filtrado)} polígonos corresponden a ciudades listadas en '{csv_path.name}'.")
            # --- GENERAR REPORTE DE CIUDADES NO ENCONTRADAS ---
            try:
                reportes_dir = script_dir / 'reportes'
                os.makedirs(str(reportes_dir), exist_ok=True)

                matched_norms = set(gdf_filtrado['_nombre_norm'].astype(str).unique())
                not_found = []
                for orig in csv_ciudades:
                    norm = normalize_name(orig)
                    if norm not in matched_norms:
                        not_found.append({'original': orig, 'normalizado': norm})

                ruta_no_encontradas = reportes_dir / 'no_encontradas.csv'
                if not_found:
                    pd.DataFrame(not_found).to_csv(str(ruta_no_encontradas), index=False, encoding='utf-8')
                    print(f"   ℹ️ {len(not_found)} entradas del CSV NO se encontraron en el GeoJSON. Reporte: {ruta_no_encontradas}")
                else:
                    # Crear un archivo vacío para dejar constancia si se desea
                    pd.DataFrame(columns=['original', 'normalizado']).to_csv(str(ruta_no_encontradas), index=False, encoding='utf-8')
                    print(f"   ✅ Todas las entradas del CSV fueron encontradas. Se creó archivo vacío: {ruta_no_encontradas}")
            except Exception as _e:
                print(f"   ⚠️ No se pudo escribir el reporte de no-encontradas: {_e}")
        except Exception as e:
            print(f"⚠️ Error al leer/filtrar con '{csv_path}': {e}")
            gdf_filtrado = gdf_todas_ciudades
    else:
        print(f"CSV '{csv_path.name}' no encontrado en {script_dir} — se procesarán todas las ciudades.")
        gdf_filtrado = gdf_todas_ciudades

    # Verificar que la columna de nombre exista
    if columna_nombre_ciudad not in gdf_todas_ciudades.columns:
        print(f"❌ ERROR: La columna '{columna_nombre_ciudad}' no se encuentra en el GeoJSON.")
        print(f"   Columnas disponibles: {list(gdf_todas_ciudades.columns)}")
        print(f"   Por favor, corrige la variable 'columna_nombre_ciudad' en el script.")
        sys.exit()

except FileNotFoundError:
    print(f"❌ ERROR: No se encontró el archivo GeoJSON: '{ruta_geojson_oficial}'")
    sys.exit() # Detiene el script
except Exception as e:
    print(f"❌ Ocurrió un error inesperado al cargar el archivo: {e}")
    sys.exit()


# --- 5. GUARDAR LOS ARCHIVOS ---

try:
    # --- TAREA 1: GUARDAR ARCHIVO "UNIDAS" ---
    print(f"\n1. Guardando archivo 'UNIDAS' (con todo)...")
    os.makedirs(str(ruta_carpeta_unidas), exist_ok=True) # Crea 'ciudades/unidas'
    # Guardar usando formato minimal (solo geometry + propiedades vacías)
    def save_geojson_minimal(path, gdf):
        feature_collection = {"type": "FeatureCollection", "features": []}
        for _, row in gdf.iterrows():
            geom = row.geometry
            geom_json = None
            try:
                if geom is None or geom.is_empty:
                    geom_json = None
                else:
                    # Si es MultiPolygon, elegimos el polígono de mayor área y lo convertimos a Polygon
                    if getattr(geom, 'geom_type', '').lower() == 'multipolygon':
                        try:
                            largest = max(geom.geoms, key=lambda p: p.area)
                            geom_to_use = largest
                        except Exception:
                            geom_to_use = geom
                    else:
                        geom_to_use = geom

                    # Convertir la geometría seleccionada a dict GeoJSON
                    geom_json = mapping(geom_to_use)
                    # En caso que por alguna razón siga reportando MultiPolygon, forzamos el tipo a Polygon
                    if geom_json and geom_json.get('type', '').lower() == 'multipolygon':
                        coords = geom_json.get('coordinates', [])
                        if isinstance(coords, list) and len(coords) > 0:
                            # Tomamos la primera parte como polygon
                            geom_json = { 'type': 'Polygon', 'coordinates': coords[0] }
            except Exception:
                # Fallback: intentar mapping directo
                try:
                    geom_json = mapping(geom)
                except Exception:
                    geom_json = None

            feature = {"type": "Feature", "properties": {}, "geometry": geom_json}
            feature_collection["features"].append(feature)

        # Escribir con indent para que quede 'desplegado' (multilínea)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(feature_collection, fh, ensure_ascii=False, indent=2)

    # Guardar solo las ciudades filtradas (si se aplicó el CSV)
    save_geojson_minimal(str(ruta_completa_unidas), gdf_filtrado)
    print(f"   -> 📁 Guardado: {ruta_completa_unidas}")

    # --- TAREA 2: GUARDAR ARCHIVOS "SOLAS" ---
    print(f"\n2. Guardando archivos 'SOLAS' (individuales)...")
    os.makedirs(str(ruta_carpeta_solas), exist_ok=True) # Crea 'ciudades/solas'

    # Contar ciudades únicas basadas en la columna de nombre
    ciudades_unicas = gdf_filtrado[columna_nombre_ciudad].unique()
    num_ciudades_unicas = len(ciudades_unicas)
    
    print(f"   Se crearán {num_ciudades_unicas} archivos individuales en '{ruta_carpeta_solas}'...")
    
    # Iterar sobre cada ciudad encontrada
    for nombre_ciudad, gdf_ciudad in gdf_filtrado.groupby(columna_nombre_ciudad):
        # Limpiar el nombre para usarlo como nombre de archivo
        nombre_archivo_limpio = str(nombre_ciudad).replace(' ', '_').replace('.', '').replace('/', '-').replace('\\', '-')

        # Definir el nombre del archivo GeoJSON (ej: "AMBATO.geojson")
        nombre_archivo_final = f"{nombre_archivo_limpio}.geojson"
        ruta_archivo_sola = ruta_carpeta_solas / nombre_archivo_final

        # Guardar el GeoDataFrame (que solo contiene los polígonos de ESTA ciudad)
        save_geojson_minimal(str(ruta_archivo_sola), gdf_ciudad)

        # Opcional: Descomenta la siguiente línea si quieres ver el progreso de cada archivo
        # print(f"      -> 📁 Guardado: {ruta_archivo_sola}")
    
    print(f"   ... ¡{num_ciudades_unicas} archivos guardados!")
    
    # ----------------------------------------

    print("\n" + "="*50)
    print("✅ ¡COMPLETADO!")
    print(f"📁 Archivo 'unidas' guardado en: {ruta_completa_unidas}")
    print(f"📁 {num_ciudades_unicas} archivos 'solas' guardados en: {ruta_carpeta_solas}")
    print("="*50)

except Exception as e:
    print(f"❌ Ocurrió un error inesperado durante el guardado: {e}")
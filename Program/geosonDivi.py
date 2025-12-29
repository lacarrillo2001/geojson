import geopandas as gpd
import sys
import os
import pandas as pd 
from pathlib import Path

# --- 1. CONFIGURACIÓN DE RUTAS ---
# Usa r'' para las rutas de Windows
# --- 1. CONFIGURACIÓN DE RUTAS ---
# Ruta del script (carpeta donde está este archivo)
script_dir = Path(__file__).resolve().parent

# El GeoJSON original con TODAS las ciudades (buscado dentro de la carpeta del script)
ruta_geojson_oficial = script_dir / 'ciudades_ecuador_poligonos_OFICIALES.geojson'

ruta_lista_csv = script_dir /'geojson.csv' 

# --- 2. RUTAS DE SALIDA (relativas a la carpeta raíz del proyecto) ---
ruta_carpeta_salida = script_dir.parent / 'ciudadesFiltradas'
ruta_carpeta_unidas = ruta_carpeta_salida / 'unidas'
ruta_carpeta_solas = ruta_carpeta_salida / 'solas'
ruta_carpeta_reportes = ruta_carpeta_salida / 'reportes'
nombre_archivo_unidas = 'ciudades_filtradas_con_centros.geojson'
nombre_archivo_excel = 'centros_ciudades_filtradas.xlsx' # Renombrado para claridad
nombre_archivo_no_encontradas = 'ciudades_no_encontradas.csv'

ruta_completa_unidas = ruta_carpeta_unidas / nombre_archivo_unidas
ruta_completa_excel = ruta_carpeta_reportes / nombre_archivo_excel
ruta_completa_no_encontradas = ruta_carpeta_reportes / nombre_archivo_no_encontradas

# --- 3. CONFIGURA LAS COLUMNAS DE UNIÓN ---
columna_geojson = 'nom_aman' # Columna en el GeoJSON oficial
columna_csv = 'Ciudad'       # Columna en tu archivo geojson.csv

try:
    # --- 4. CARGAR ARCHIVOS ---
    print(f"Cargando TODOS los polígonos desde: {ruta_geojson_oficial}...")
    # --- CORRECCIÓN: Leer GeoJSON como UTF-8 ---
    gdf_todas_ciudades = gpd.read_file(str(ruta_geojson_oficial), encoding='utf-8')
    print(f"   -> Se encontraron {len(gdf_todas_ciudades)} polígonos.")

    print(f"Cargando tu lista de ciudades desde: {ruta_lista_csv}...")
    df_lista_ciudades = pd.read_csv(str(ruta_lista_csv), encoding='utf-8', sep=';')
    print(f"   -> Se encontraron {len(df_lista_ciudades)} ciudades en tu lista CSV.")
    
    # --- 5. PRE-PROCESAR GEOJSON (Calcular Centroides) ---
    print("Pre-procesando GeoJSON (calculando centroides)...")
    print("   -> Reproyectando a EPSG:4326 (Lat/Lon)...")
    gdf_todas_ciudades = gdf_todas_ciudades.to_crs("EPSG:4326")

    print("   -> Calculando centroides (lat/lon)...")
    centros_lat_lon = gdf_todas_ciudades.geometry.to_crs("EPSG:32717").centroid.to_crs("EPSG:4326")
    gdf_todas_ciudades['latitud_centro'] = centros_lat_lon.y
    gdf_todas_ciudades['longitud_centro'] = centros_lat_lon.x

    # --- CORRECCIÓN 2: Normalizar mayúsculas antes de unir ---
    print("   -> Normalizando texto (mayúsculas) para la unión...")
    # Convertir ambas columnas de unión a mayúsculas para asegurar la coincidencia
    gdf_todas_ciudades[columna_geojson] = gdf_todas_ciudades[columna_geojson].str.upper()
    df_lista_ciudades[columna_csv] = df_lista_ciudades[columna_csv].str.upper()
    # --------------------------------------------------------
    
except FileNotFoundError as e:
    print(f"❌ ERROR: No se encontró un archivo: {e.filename}")
    print("   Por favor, revisa las variables 'ruta_geojson_oficial' y 'ruta_lista_csv'.")
    sys.exit() 
except Exception as e:
    print(f"❌ Ocurrió un error inesperado al cargar los archivos: {e}")
    sys.exit()


# --- 6. FILTRAR GEOJSON USANDO EL CSV (Merge) ---
print(f"\nIniciando filtro: uniendo donde '{columna_geojson}' == '{columna_csv}'...")

try:
    # El GeoDataFrame con solo las ciudades de tu lista
    gdf_filtrado = gdf_todas_ciudades.merge(
        df_lista_ciudades,
        left_on=columna_geojson,
        right_on=columna_csv
    )

    # --- 7. VERIFICAR Y PROCESAR RESULTADOS ---
    
    # --- CASO 1: NO SE ENCONTRÓ NADA ---
    if gdf_filtrado.empty:
        print("\n" + "!"*50)
        print("❌ ADVERTENCIA: No se encontró ninguna coincidencia.")
        print(f"   El filtro resultó en 0 ciudades.")
        print("   MOTIVOS POSIBLES:")
        print(f"   1. Los nombres de las columnas '{columna_geojson}' o '{columna_csv}' son incorrectos.")
        print(f"   2. Los nombres DENTRO de las columnas no coinciden (ej. 'Baños' vs 'Banos' [sin tilde]).")
        
        print(f"\nCreando reporte de {len(df_lista_ciudades)} ciudades 'NO ENCONTRADAS'...")
        ruta_carpeta_reportes.mkdir(parents=True, exist_ok=True)
        df_lista_ciudades.to_csv(str(ruta_completa_no_encontradas), index=False, sep=';', encoding='utf-8-sig')
        print(f"   -> 📝 Reporte guardado en: {ruta_completa_no_encontradas}")
        print("!"*50)
    
    # --- CASO 2: SÝ SE ENCONTRARON CIUDADES ---
    else:
        print(f"\n¡Éxito! Se encontraron {len(gdf_filtrado)} polígonos coincidentes de tu lista.")
        
        # --- TAREA 1: GENERAR REPORTE EXCEL ---
        print(f"\n1. Generando reporte Excel de centros...")
        ruta_carpeta_reportes.mkdir(parents=True, exist_ok=True)
        df_excel = gdf_filtrado[[columna_csv, 'latitud_centro', 'longitud_centro']].copy()
        df_excel.rename(columns={
            columna_csv: 'Ciudad',
            'latitud_centro': 'Latitud',
            'longitud_centro': 'Longitud'
        }, inplace=True)
        df_excel.drop_duplicates(subset=['Ciudad'], inplace=True)
        df_excel.to_excel(ruta_completa_excel, index=False)
        print(f"   -> 📝 Reporte Excel guardado en: {ruta_completa_excel}")

        # --- TAREA 2: PREPARAR GEOJSON (Polígonos + Puntos) ---
        print("\n2. Preparando GeoJSON (Polígonos + Puntos)...")
        gdf_poligonos_filtrados = gdf_filtrado.copy()
        gdf_puntos_filtrados = gdf_filtrado.copy()
        gdf_puntos_filtrados.geometry = gpd.points_from_xy(
            gdf_puntos_filtrados['longitud_centro'], 
            gdf_puntos_filtrados['latitud_centro']
        )
        gdf_poligonos_filtrados['tipo_geometria'] = 'Poligono'
        gdf_puntos_filtrados['tipo_geometria'] = 'Centroide'
        
        gdf_completo_filtrado = gpd.GeoDataFrame(
            pd.concat([gdf_poligonos_filtrados, gdf_puntos_filtrados], ignore_index=True),
            crs="EPSG:4326"
        )
        print(f"   -> Total de Features a guardar: {len(gdf_completo_filtrado)}")

        # --- TAREA 3: GUARDAR ARCHIVO "UNIDAS" ---
        print(f"\n3. Guardando archivo GeoJSON 'UNIDAS'...")
        ruta_carpeta_unidas.mkdir(parents=True, exist_ok=True)
        gdf_completo_filtrado.to_file(str(ruta_completa_unidas), driver='GeoJSON')
        print(f"   -> 📝 Guardado: {ruta_completa_unidas}")

        # --- TAREA 4: GUARDAR ARCHIVOS "SOLAS" ---
        print(f"\n4. Guardando archivos GeoJSON 'SOLAS'...")
        ruta_carpeta_solas.mkdir(parents=True, exist_ok=True)
        
        ciudades_unicas = gdf_completo_filtrado[columna_csv].unique()
        num_ciudades_unicas = len(ciudades_unicas)
        print(f"   Se crearán {num_ciudades_unicas} archivos individuales en '{ruta_carpeta_solas}'...")
        
        for nombre_ciudad, gdf_ciudad in gdf_completo_filtrado.groupby(columna_csv):
            nombre_archivo_limpio = str(nombre_ciudad).replace(' ', '_').replace('.', '').replace('/', '-').replace('\\', '-')
            nombre_archivo_final = f"{nombre_archivo_limpio}.geojson"
            ruta_archivo_sola = ruta_carpeta_solas / nombre_archivo_final
            gdf_ciudad.to_file(str(ruta_archivo_sola), driver='GeoJSON')
        print(f"   ... ¡{num_ciudades_unicas} archivos guardados!")

        # --- TAREA 5: BUSCAR Y GUARDAR "NO ENCONTRADAS" ---
        print(f"\n5. Buscando ciudades 'NO ENCONTRADAS'...")
        # Obtenemos los nombres en mayúscula de las ciudades encontradas
        ciudades_encontradas = gdf_filtrado[columna_csv].unique()
        # Comparamos contra la lista original (que ya convertimos a mayúscula)
        df_no_encontradas = df_lista_ciudades[~df_lista_ciudades[columna_csv].isin(ciudades_encontradas)]
        
        if df_no_encontradas.empty:
            print(f"   -> ¡Buenas noticias! Todas las {len(df_lista_ciudades)} ciudades de tu lista fueron encontradas.")
            ruta_carpeta_reportes.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(columns=df_lista_ciudades.columns).to_csv(str(ruta_completa_no_encontradas), index=False, sep=';', encoding='utf-8-sig')
        else:
            print(f"   -> 🚨 Se encontraron {len(df_no_encontradas)} ciudades de tu lista que NO coincidieron.")
            ruta_carpeta_reportes.mkdir(parents=True, exist_ok=True)
            df_no_encontradas.to_csv(str(ruta_completa_no_encontradas), index=False, sep=';', encoding='utf-8-sig')
            print(f"   -> 📝 Reporte guardado en: {ruta_completa_no_encontradas}")
        
        # --- RESUMEN FINAL ---
        print("\n" + "="*50)
        print("✅ ¡COMPLETADO!")
        print(f"📝 Reporte Excel guardado en: {ruta_completa_excel}")
        print(f"📝 Archivo 'unidas' (GeoJSON) guardado en: {ruta_completa_unidas}")
        print(f"📝 {num_ciudades_unicas} archivos 'solas' (GeoJSON) guardados en: {ruta_carpeta_solas}")
        print(f"📝 Reporte 'no encontradas' (CSV) guardado en: {ruta_completa_no_encontradas}")
        print("="*50)

except KeyError as e:
    print(f"❌ ERROR de Columna: No se encontró la columna {e}.")
    print("   Por favor, revisa los nombres en las variables 'columna_geojson' y 'columna_csv' y corrígelos.")
except Exception as e:
    print(f"❌ Ocurrió un error inesperado durante el procesamiento: {e}")
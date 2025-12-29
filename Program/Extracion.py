import geopandas as gpd
from pathlib import Path

# --- CONFIGURACIÓN ---
# 1. La ruta a tu archivo .gpkg (relativa al directorio del script)
script_dir = Path(__file__).resolve().parent
ruta_al_geopackage = script_dir / 'MARCO_GEOESTADISTICO' / 'BNCPV22.gpkg'

# 2. El nombre de la capa que identificamos
nombre_de_la_capa = 'aream_a' 

# 3. Nombre del archivo de salida
nombre_archivo_geojson = 'ciudades_ecuador_poligonos_OFICIALES.geojson'
ruta_salida = script_dir.parent / nombre_archivo_geojson

# --- CÓDIGO ---
try:
    print(f"Cargando capa '{nombre_de_la_capa}' desde {ruta_al_geopackage}...")
    
    # Le decimos a geopandas que lea el archivo .gpkg Y especifique la capa
    gdf_ciudades = gpd.read_file(
        str(ruta_al_geopackage), 
        layer=nombre_de_la_capa
    )   
    
    # Asegurarse de que esté en el formato estándar (EPSG:4326)
    gdf_ciudades = gdf_ciudades.to_crs("EPSG:4326")
    
    print(f"¡Capa '{nombre_de_la_capa}' cargada con éxito!")
    print(f"Total de polígonos/ciudades encontradas: {len(gdf_ciudades)}")

    # Opcional: Imprime las columnas para ver qué datos tiene
    print("\nColumnas disponibles en los datos:")
    print(list(gdf_ciudades.columns))

    # Guardar como GeoJSON
    gdf_ciudades.to_file(str(ruta_salida), driver='GeoJSON')
    
    print("\n" + "=" * 50)
    print("✅ ¡COMPLETADO!")
    print(f"📁 Archivo GeoJSON guardado en: {ruta_salida}")
    print("🌐 Visualiza en https://geojson.io")

except Exception as e:
    print(f"❌ ERROR: No se pudo leer la capa '{nombre_de_la_capa}'.")
    print(f"   Asegúrate de que el nombre de la capa sea exacto.")
    print(f"   Error: {e}")
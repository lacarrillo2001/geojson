import fiona
from pathlib import Path

# --- ¡IMPORTANTE! ---
# Ruta relativa al directorio del script
script_dir = Path(__file__).resolve().parent
ruta_al_geopackage = script_dir / 'MARCO_GEOESTADISTICO' / 'BNCPV22.gpkg' 

try:
    print(f"Listando capas dentro de: {ruta_al_geopackage}\n")
    
    # Listar todas las capas disponibles en el GeoPackage
    nombres_de_capas = fiona.listlayers(str(ruta_al_geopackage))
    
    print("Capas encontradas:")
    for i, nombre in enumerate(nombres_de_capas):
        print(f"  {i+1}: {nombre}")

except Exception as e:
    print(f"❌ ERROR: No se pudo leer el archivo GeoPackage en '{ruta_al_geopackage}'")
    print(f"   Asegúrate de que la ruta sea correcta y apunte al archivo .gpkg")
    print(f"   Error: {e}")
#!/usr/bin/env python3
import sys
import gpxpy
import rasterio
from rasterio.features import rasterize
from shapely.geometry import LineString
import geopandas as gpd
import numpy as np
from pathlib import Path
from PIL import Image


def normalize_name(name: str) -> str:
    """Normaliza el nombre de la carpeta para usarlo como prefijo."""
    return (
        name.lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ñ", "n")
    )


def load_gpx(gpx_path: Path) -> LineString:
    """Carga un GPX y devuelve una LineString en WGS84."""
    with open(gpx_path, "r") as f:
        gpx = gpxpy.parse(f)

    coords = []
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                coords.append((point.longitude, point.latitude))

    return LineString(coords)


def draw_route_on_tiff(tiff_path: Path, line: LineString, output_tif: Path, output_png: Path):
    """Rasteriza la ruta sobre el TIFF y genera TIFF + PNG."""
    with rasterio.open(tiff_path) as src:
        profile = src.profile
        image = src.read()

        # Reproyectar ruta al CRS del TIFF
        gdf = gpd.GeoDataFrame(geometry=[line], crs="EPSG:4326")
        gdf = gdf.to_crs(src.crs)

        # Rasterizar línea
        mask = rasterize(
            [(gdf.geometry.iloc[0], 255)],
            out_shape=(src.height, src.width),
            transform=src.transform,
            fill=0,
            dtype=np.uint8
        )

    # Pintar la ruta en rojo
    image[0][mask > 0] = image[0].max()
    image[1][mask > 0] = image[1].min()
    image[2][mask > 0] = image[2].min()

    # Guardar TIFF
    with rasterio.open(output_tif, "w", **profile) as dst:
        dst.write(image)

    # Convertir a PNG
    rgb = np.transpose(image[:3], (1, 2, 0))

    rgb_min = rgb.min()
    rgb_max = rgb.max()

    if rgb_max > rgb_min:
        rgb = ((rgb - rgb_min) / (rgb_max - rgb_min) * 255).astype(np.uint8)
    else:
        rgb = np.zeros_like(rgb, dtype=np.uint8)

    Image.fromarray(rgb).save(output_png)


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <ruta>")
        sys.exit(1)

    folder = Path(sys.argv[1])
    if not folder.exists() or not folder.is_dir():
        print(f"ERROR: La ruta '{folder}' no existe o no es un directorio.")
        sys.exit(1)

    # Buscar GPX y TIFF dentro de la carpeta
    gpx_files = list(folder.glob("*.gpx"))
    tiff_files = list(folder.glob("*.tif")) + list(folder.glob("*.tiff"))

    if not gpx_files:
        print("ERROR: No se encontró ningún archivo .gpx en la carpeta.")
        sys.exit(1)

    if not tiff_files:
        print("ERROR: No se encontró ningún archivo .tif/.tiff en la carpeta.")
        sys.exit(1)

    gpx_path = gpx_files[0]
    tiff_path = tiff_files[0]

    print(f"GPX encontrado: {gpx_path.name}")
    print(f"TIFF encontrado: {tiff_path.name}")

    # Normalizar nombre de carpeta
    prefix = normalize_name(folder.name)

    output_tif = folder / f"{prefix}-mapa_con_ruta.tif"
    output_png = folder / f"{prefix}-mapa_con_ruta.png"

    # Procesar GPX
    line = load_gpx(gpx_path)

    # Generar mapas
    draw_route_on_tiff(tiff_path, line, output_tif, output_png)

    print(f"Generado: {output_tif}")
    print(f"Generado: {output_png}")


if __name__ == "__main__":
    main()

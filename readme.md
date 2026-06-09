# 🗺️ Generador de mapas con ruta GPX sobre GeoTIFF  
**Script:** `main.py`  
**Función principal:** Dibuja una ruta GPX sobre una imagen satelital GeoTIFF y genera dos archivos de salida:  
- Un **TIFF** con la ruta rasterizada  
- Un **PNG** normalizado para visualización

---

## 📌 Descripción

Este script procesa una carpeta que contenga:

- Un archivo **GPX** con una ruta
- Un archivo **TIFF / TIF** (por ejemplo, una imagen satelital Sentinel‑2)

A partir de ellos:

1. **Lee la ruta GPX** y la convierte en una `LineString` (WGS84).  
2. **Reproyecta la ruta** al CRS del GeoTIFF.  
3. **Rasteriza la ruta** sobre la imagen.  
4. **Pinta la ruta en rojo** sobre el TIFF original.  
5. **Genera dos archivos de salida** dentro de la misma carpeta:
   - `<nombre_normalizado>-mapa_con_ruta.tif`
   - `<nombre_normalizado>-mapa_con_ruta.png`

El nombre se normaliza para evitar espacios, acentos y caracteres problemáticos.

---

## 📁 Estructura esperada de la carpeta

```
mi_ruta/
 ├── ruta_original.gpx
 ├── imagen_satelite.tif
```

El script tomará **el primer GPX** y **el primer TIFF** que encuentre.

---

## ▶️ Uso

Ejecuta el script pasando como argumento la carpeta que contiene los archivos:

```bash
python main.py <ruta_de_la_carpeta>
```

Ejemplo:

```bash
python main.py ./data/Capileira-Veleta
```

Si todo es correcto, verás una salida similar:

```
GPX encontrado: Capileira-Veleta.gpx
TIFF encontrado: Sentinel-2_L2A.tif
Generado: capileira_veleta-mapa_con_ruta.tif
Generado: capileira_veleta-mapa_con_ruta.png
```

---

## 📦 Dependencias

El script utiliza las siguientes librerías:

- `gpxpy`
- `rasterio`
- `shapely`
- `geopandas`
- `numpy`
- `Pillow`
- `pathlib`

Puedes instalarlas con:

```bash
pip install gpxpy rasterio shapely geopandas numpy pillow
```

> **Nota:** `geopandas` y `rasterio` pueden requerir dependencias del sistema (GDAL).  
> En Linux/Mac suele ser necesario instalar GDAL previamente.

---

## 🧠 Funcionamiento interno (resumen técnico)

- `normalize_name()`  
  Normaliza el nombre de la carpeta para usarlo como prefijo de salida.

- `load_gpx()`  
  Carga el GPX y genera una `LineString` con las coordenadas.

- `draw_route_on_tiff()`  
  - Reproyecta la ruta al CRS del TIFF  
  - Rasteriza la línea  
  - Pinta la ruta en rojo  
  - Guarda TIFF y PNG

- `main()`  
  - Valida argumentos  
  - Busca GPX y TIFF  
  - Genera nombres de salida  
  - Ejecuta el procesamiento

---

## 📝 Salida generada

Dentro de la misma carpeta se crearán:

```
<nombre_normalizado>-mapa_con_ruta.tif
<nombre_normalizado>-mapa_con_ruta.png
```

El PNG se normaliza a 0–255 para asegurar una visualización correcta.

---

## ⚠️ Errores comunes

- **No se encontró ningún archivo .gpx**  
  La carpeta debe contener al menos un GPX.

- **No se encontró ningún archivo .tif/.tiff**  
  Asegúrate de incluir una imagen GeoTIFF válida.

- **Problemas con GDAL / Rasterio**  
  Instala GDAL desde tu gestor de paquetes antes de instalar Rasterio.

"""Descarga y caché de los archivos JSON de openfootball/football.json."""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://raw.githubusercontent.com/openfootball/football.json/master"

# alias en español -> código del archivo en openfootball
LIGAS = {
    "laliga": "es.1",
    "ligamx": "mx.1",
}


class FuenteError(Exception):
    """No se pudo obtener o leer la liga y temporada pedidas."""


def _codigo(liga):
    return LIGAS.get(liga.lower().replace("-", "").replace("_", ""), liga)


def _carpeta_cache():
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "apifutbol"


def cargar(liga, temporada, base=None, usar_cache=True):
    """Devuelve el dict del archivo de la liga y temporada.

    liga: "laliga", "ligamx" o un código de openfootball como "es.2".
    temporada: "2024-25".
    base: carpeta local con la misma estructura que el repositorio
          (<base>/2024-25/es.1.json) o una URL. Sin base se usa GitHub.
    """
    codigo = _codigo(liga)
    ruta = f"{temporada}/{codigo}.json"
    base = base or os.environ.get("APIFUTBOL_FUENTE") or BASE_URL

    if not base.startswith(("http://", "https://")):
        archivo = Path(base) / ruta
        if not archivo.is_file():
            raise FuenteError(f"No existe {archivo}")
        return json.loads(archivo.read_text(encoding="utf-8"))

    cache = _carpeta_cache() / temporada / f"{codigo}.json"
    if usar_cache and cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    url = f"{base.rstrip('/')}/{ruta}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            texto = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise FuenteError(
                f"La fuente no tiene {codigo} en la temporada {temporada}."
            ) from e
        raise FuenteError(f"Error {e.code} al pedir {url}") from e
    except urllib.error.URLError as e:
        raise FuenteError(f"Sin conexión con {url}: {e.reason}") from e

    datos = json.loads(texto)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(texto, encoding="utf-8")
    return datos

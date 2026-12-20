"""Resultados de fútbol gratis, sin clave de API, desde openfootball (CC0)."""

from .fuente import LIGAS, cargar, FuenteError
from .calculo import partidos, tabla, marcador

__all__ = ["LIGAS", "cargar", "FuenteError", "partidos", "tabla", "marcador"]
__version__ = "0.1.0"

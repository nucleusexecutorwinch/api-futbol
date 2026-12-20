"""Filtros de partidos y tabla de posiciones calculada a partir de los marcadores."""

import re
import unicodedata

_JORNADA = re.compile(r"(?:^|, )Matchday (\d+)$")


def _norm(texto):
    sin = unicodedata.normalize("NFD", texto)
    return "".join(c for c in sin if unicodedata.category(c) != "Mn").lower()


def marcador(partido):
    """Marcador a los 90 minutos como (goles_local, goles_visitante), o None si no se jugó."""
    s = partido.get("score")
    if isinstance(s, dict):
        s = s.get("ft")
    if isinstance(s, (list, tuple)) and len(s) == 2:
        return int(s[0]), int(s[1])
    return None


def jornada(partido):
    """Número de jornada de la fase regular, o None (liguilla, playoffs)."""
    m = _JORNADA.search(partido["round"])
    return int(m.group(1)) if m else None


def partidos(datos, equipo=None, jornada_num=None, torneo=None, solo_jugados=True):
    """Lista de partidos filtrada.

    equipo: texto que debe aparecer en el nombre de alguno de los dos equipos
            (sin distinguir mayúsculas ni tildes).
    torneo: "apertura" o "clausura" (Liga MX).
    """
    res = []
    for p in datos["matches"]:
        if solo_jugados and marcador(p) is None:
            continue
        if equipo:
            e = _norm(equipo)
            if e not in _norm(p["team1"]) and e not in _norm(p["team2"]):
                continue
        if jornada_num is not None and jornada(p) != jornada_num:
            continue
        if torneo and not _norm(p["round"]).startswith(_norm(torneo)):
            continue
        res.append(p)
    return res


def tabla(datos, torneo=None):
    """Tabla de la fase regular: 3 puntos por victoria, 1 por empate.

    Orden: puntos, diferencia de goles, goles a favor, nombre. El desempate
    oficial de cada liga puede ser otro (por ejemplo, el enfrentamiento
    directo en LaLiga), así que en empates de puntos revisa la fuente oficial.
    """
    filas = {}
    for p in partidos(datos, torneo=torneo):
        if jornada(p) is None:
            continue
        gl, gv = marcador(p)
        for nombre in (p["team1"], p["team2"]):
            filas.setdefault(
                nombre,
                {"equipo": nombre, "pj": 0, "g": 0, "e": 0, "p": 0, "gf": 0, "gc": 0},
            )
        for nombre, a_favor, en_contra in (
            (p["team1"], gl, gv),
            (p["team2"], gv, gl),
        ):
            f = filas[nombre]
            f["pj"] += 1
            f["gf"] += a_favor
            f["gc"] += en_contra
            if a_favor > en_contra:
                f["g"] += 1
            elif a_favor == en_contra:
                f["e"] += 1
            else:
                f["p"] += 1
    for f in filas.values():
        f["dg"] = f["gf"] - f["gc"]
        f["pts"] = 3 * f["g"] + f["e"]
    orden = sorted(
        filas.values(), key=lambda f: (-f["pts"], -f["dg"], -f["gf"], f["equipo"])
    )
    for i, f in enumerate(orden, 1):
        f["pos"] = i
    return orden

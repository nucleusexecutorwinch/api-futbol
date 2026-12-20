import argparse
import sys

from .calculo import jornada, marcador, partidos, tabla
from .fuente import LIGAS, FuenteError, cargar


def _resultados(args):
    datos = cargar(args.liga, args.temporada, base=args.fuente)
    lista = partidos(
        datos, equipo=args.equipo, jornada_num=args.jornada, torneo=args.torneo
    )
    if args.ultimos:
        lista = lista[-args.ultimos:]
    for p in lista:
        gl, gv = marcador(p)
        print(f"{p['date']}  {p['team1']} {gl}-{gv} {p['team2']}  ({p['round']})")
    print(f"{len(lista)} partidos", file=sys.stderr)


def _tabla(args):
    datos = cargar(args.liga, args.temporada, base=args.fuente)
    if args.torneo is None and any(
        p["round"].lower().startswith(("apertura", "clausura")) for p in datos["matches"]
    ):
        raise FuenteError("Esta liga tiene dos torneos al año: usa --torneo apertura o clausura.")
    filas = tabla(datos, torneo=args.torneo)
    print(f"{'#':>2}  {'Equipo':<28} {'PJ':>3} {'G':>3} {'E':>3} {'P':>3} {'GF':>4} {'GC':>4} {'DG':>4} {'Pts':>4}")
    for f in filas[: args.top or None]:
        print(
            f"{f['pos']:>2}  {f['equipo']:<28} {f['pj']:>3} {f['g']:>3} {f['e']:>3} "
            f"{f['p']:>3} {f['gf']:>4} {f['gc']:>4} {f['dg']:>+4} {f['pts']:>4}"
        )


def _ligas(_args):
    for alias, codigo in LIGAS.items():
        print(f"{alias:<8} -> {codigo}")
    print("Cualquier otro código de openfootball también sirve (por ejemplo es.2).")


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="apifutbol", description="Resultados de fútbol desde openfootball, sin clave de API."
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comunes(p):
        p.add_argument("liga", help="laliga, ligamx o un código como es.2")
        p.add_argument("temporada", help="por ejemplo 2024-25")
        p.add_argument("--fuente", help="carpeta local o URL con la estructura de football.json")
        p.add_argument("--torneo", choices=["apertura", "clausura"], help="solo Liga MX")

    r = sub.add_parser("resultados", help="lista de marcadores")
    comunes(r)
    r.add_argument("--equipo")
    r.add_argument("--jornada", type=int)
    r.add_argument("--ultimos", type=int, help="solo los últimos N partidos")
    r.set_defaults(fn=_resultados)

    t = sub.add_parser("tabla", help="tabla de posiciones de la fase regular")
    comunes(t)
    t.add_argument("--top", type=int)
    t.set_defaults(fn=_tabla)

    l = sub.add_parser("ligas", help="alias disponibles")
    l.set_defaults(fn=_ligas)

    args = ap.parse_args(argv)
    try:
        args.fn(args)
    except FuenteError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0

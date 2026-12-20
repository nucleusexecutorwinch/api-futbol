from apifutbol import cargar, partidos, tabla, marcador

liga = cargar("laliga", "2024-25")
barca = partidos(liga, equipo="FC Barcelona")
victorias = sum(
    1 for p in barca
    if (marcador(p)[0] > marcador(p)[1]) == (p["team1"] == "FC Barcelona")
    and marcador(p)[0] != marcador(p)[1]
)
print(len(barca), "partidos,", victorias, "victorias")
print(tabla(liga)[0]["equipo"], tabla(liga)[0]["pts"], "puntos")

mx = cargar("ligamx", "2024-25")
final = partidos(mx, torneo="clausura")[-2:]
for p in final:
    print(p["date"], p["team1"], *marcador(p), p["team2"])

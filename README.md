# API fútbol gratis: resultados de LaLiga y Liga MX sin clave

![API fútbol gratis: resultados y tablas de LaLiga y Liga MX en Python](assets/banner.webp)

Es una API de fútbol gratis que no pide registro ni clave: un cliente de Python (solo biblioteca estándar) y una línea de comandos que leen los resultados de LaLiga y Liga MX desde [openfootball](https://github.com/openfootball/football.json), datos de dominio público (CC0). Con ella sacas marcadores por equipo y jornada y calculas la tabla de posiciones de la fase regular.

Actualizado el 20 de diciembre de 2026.

## Instalación

```bash
git clone https://github.com/nucleusexecutorwinch/api-futbol.git
cd api-futbol
python3 -m apifutbol ligas
```

Necesita Python 3.8 o superior y nada más. La primera consulta de cada liga y temporada baja un archivo JSON de GitHub y lo guarda en `~/.cache/apifutbol`; las siguientes salen de ahí.

## Ejemplos en la terminal

Tabla final de LaLiga 2024-25, calculada a partir de los 380 marcadores:

```bash
python3 -m apifutbol tabla laliga 2024-25 --top 5
```

```text
 #  Equipo                        PJ   G   E   P   GF   GC   DG  Pts
 1  FC Barcelona                  38  28   4   6  102   39  +63   88
 2  Real Madrid CF                38  26   6   6   78   38  +40   84
 3  Club Atlético de Madrid       38  22  10   6   68   30  +38   76
 4  Athletic Club                 38  19  13   6   54   29  +25   70
 5  Villarreal CF                 38  20  10   8   71   51  +20   70
```

Últimos tres partidos del Barcelona esa temporada:

```bash
python3 -m apifutbol resultados laliga 2024-25 --equipo "FC Barcelona" --ultimos 3
```

```text
2025-05-15  RCD Espanyol de Barcelona 0-2 FC Barcelona  (Matchday 36)
2025-05-18  FC Barcelona 2-3 Villarreal CF  (Matchday 37)
2025-05-25  Athletic Club 0-3 FC Barcelona  (Matchday 38)
```

El filtro `--equipo` busca el texto en el nombre sin distinguir mayúsculas ni tildes, así que `barcelona` también trae al Espanyol de Barcelona. Los nombres de las jornadas vienen en inglés porque así están en la fuente.

## Liga MX: Apertura y Clausura

La Liga MX juega dos torneos al año, así que la tabla pide `--torneo`:

```bash
python3 -m apifutbol tabla ligamx 2024-25 --torneo apertura --top 4
```

```text
 #  Equipo                        PJ   G   E   P   GF   GC   DG  Pts
 1  Cruz Azul                     17  13   3   1   39   12  +27   42
 2  Deportivo Toluca              17  10   5   2   38   16  +22   35
 3  UANL Tigres                   17  10   4   3   25   15  +10   34
 4  Pumas UNAM                    17   9   4   4   21   13   +8   31
```

La tabla cuenta solo las 17 jornadas de la fase regular; la liguilla y el play-in quedan fuera, pero siguen disponibles con `resultados`. La final del Clausura 2025:

```bash
python3 -m apifutbol resultados ligamx 2024-25 --torneo clausura --equipo Toluca --ultimos 2
```

```text
2025-05-22  CF América 0-0 Deportivo Toluca  (Clausura Playoffs, Final)
2025-05-25  Deportivo Toluca 2-0 CF América  (Clausura Playoffs, Final)
```

## Uso desde Python

```python
from apifutbol import cargar, partidos, tabla, marcador

liga = cargar("laliga", "2024-25")
barca = partidos(liga, equipo="FC Barcelona")
print(len(barca), "partidos")        # 38 partidos
print(tabla(liga)[0]["equipo"])      # FC Barcelona

for p in partidos(cargar("ligamx", "2024-25"), torneo="clausura")[-2:]:
    print(p["date"], p["team1"], *marcador(p), p["team2"])
```

El archivo [ejemplo.py](ejemplo.py) hace esto mismo. `partidos()` devuelve los diccionarios tal como vienen en la fuente (`date`, `time`, `round`, `team1`, `team2`, `score`), y `marcador()` te da el resultado a los 90 minutos como `(local, visitante)`.

## Qué incluye la fuente

| Liga | Código | Temporadas en la fuente |
|---|---|---|
| LaLiga (Primera División) | `es.1`, alias `laliga` | 2021-22 a 2026-27 |
| Liga MX | `mx.1`, alias `ligamx` | solo 2024-25 |

Cada archivo trae fecha, hora, equipos y marcador (medio tiempo cuando existe); no hay goleadores, tarjetas ni alineaciones. Cualquier otro código de openfootball funciona igual, por ejemplo `es.2` para la Segunda División de 2024-25. Si una liga o temporada no existe, el programa lo dice y termina con error en lugar de inventar datos. Con `--fuente` apuntas a una carpeta local o a otra URL con la misma estructura (`2024-25/es.1.json`), y así se usa sin conexión.

## Pruebas sin red

```bash
python3 -m unittest discover -s tests -t .
```

Las ocho pruebas usan un recorte pequeño de los archivos reales en `tests/fixtures` (30 partidos de las tres primeras jornadas de LaLiga y 29 de la Liga MX), así que corren sin internet. Comprueban la lectura por alias, el filtro por equipo, los formatos de marcador, la tabla y los errores de la línea de comandos.

## Preguntas frecuentes

### ¿Existe una API de fútbol gratis sin clave?

Sí. Los archivos de openfootball son JSON públicos en GitHub y se leen con una petición normal, sin cuenta ni clave. Este cliente solo añade filtros, caché y el cálculo de la tabla.

### ¿Trae resultados en vivo?

No. Son archivos que mantienen voluntarios y se actualizan con retraso, más aún en la temporada en curso. Sirven para consultar torneos terminados, estudiar datos o practicar con tablas, no para seguir un partido minuto a minuto.

### ¿Por qué mi tabla puede diferir de la oficial?

Aquí se ordena por puntos, diferencia de goles y goles a favor. Cada liga tiene su propio criterio de desempate (en LaLiga cuenta primero el enfrentamiento directo), de modo que dos equipos con los mismos puntos pueden aparecer en otro orden. En LaLiga 2024-25 el Athletic y el Villarreal terminaron con 70 puntos y aquí el Athletic queda delante por diferencia de goles.

### ¿Puedo usar los datos en un proyecto propio?

Sí. El repositorio de openfootball los dedica al dominio público bajo [CC0 1.0](https://github.com/openfootball/football.json/blob/master/LICENSE.md). El código de este repositorio es MIT.

### ¿Y los goleadores?

Esta fuente no los incluye. Para una tabla de goleadores de selecciones, mira el repositorio [goleadores-del-mundial](https://github.com/nucleusexecutorwinch/goleadores-del-mundial) y su explicación en [goleadores del Mundial: tabla histórica y goleador por edición](https://nucleusexecutorwinch.github.io/api-futebol-gratis/es/goleadores-del-mundial/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

## Fuente y licencia

- Datos: [openfootball/football.json](https://github.com/openfootball/football.json), CC0 1.0. Los archivos de prueba son un recorte de esos datos.
- Código: MIT, ver [LICENSE](LICENSE).

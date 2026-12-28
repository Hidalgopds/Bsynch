"""Hermaniland: coaches and formations.

Coaches are real managers; "guest" marks four Bayern names the family asked for who are better known as
players or directors. style is what the coach improves (tier 1 to 3 = how much):
  att attack - mid control of the ball - def defence - chem team chemistry
"""

_COACHES = """
Rinus Michels|Ajax 1971|att|3
Johan Cruyff|Barcelona 1992|att|3
Pep Guardiola|Barcelona, Man City|mid|3
Arrigo Sacchi|AC Milan 1989|def|3
Sir Alex Ferguson|Man United|chem|3
Mário Zagallo|Brasil 1970|att|3
Helenio Herrera|Inter 1965|def|3
José Mourinho|Porto, Inter|def|3
Carlo Ancelotti|AC Milan, Real Madrid|chem|3
Bob Paisley|Liverpool 1977-81|mid|3
Jürgen Klopp|Liverpool 2019|att|2
Zinedine Zidane|Real Madrid 2016-18|chem|3
Lionel Scaloni|Argentina 2022|chem|2
Vicente del Bosque|España 2010|mid|3
César Luis Menotti|Argentina 1978|att|2
Carlos Bilardo|Argentina 1986|def|3
Franz Beckenbauer|Alemania 1990|chem|2
Marcello Lippi|Italia 2006|def|2
Didier Deschamps|Francia 2018|def|2
Aimé Jacquet|Francia 1998|def|2
Joachim Löw|Alemania 2014|att|2
Luiz Felipe Scolari|Brasil 2002|chem|2
Carlos Alberto Parreira|Brasil 1994|def|2
Enzo Bearzot|Italia 1982|chem|2
Helmut Schön|Alemania 1974|mid|2
Alf Ramsey|Inglaterra 1966|def|2
Vicente Feola|Brasil 1958|att|2
Aymoré Moreira|Brasil 1962|chem|1
Sepp Herberger|Alemania 1954|chem|2
Juan López Fontana|Uruguay 1950|chem|2
Telê Santana|São Paulo 1992|att|2
Carlos Bianchi|Boca Juniors 2000|def|2
Marcelo Gallardo|River Plate 2018|att|2
Osvaldo Zubeldía|Estudiantes 1968|def|2
Marcelo Bielsa|Leeds, Athletic Club|att|2
Francisco Maturana|Atlético Nacional 1989|mid|2
Óscar Washington Tabárez|Uruguay 2010|chem|2
Ricardo Gareca|Perú 2018|chem|1
Jorge Jesus|Flamengo 2019|att|1
Abel Ferreira|Palmeiras 2021|def|1
Fernando Diniz|Fluminense 2023|mid|1
Miguel Muñoz|Real Madrid 1966|att|2
Béla Guttmann|Benfica 1962|att|2
Jock Stein|Celtic 1967|att|2
Sir Matt Busby|Man United 1968|chem|2
Ştefan Kovács|Ajax 1973|mid|1
Brian Clough|Nottingham Forest 1980|chem|2
Ernst Happel|Feyenoord, Hamburgo|def|2
Giovanni Trapattoni|Juventus 1985|def|2
Fabio Capello|AC Milan 1994|def|2
Louis van Gaal|Ajax 1995|mid|2
Ottmar Hitzfeld|Dortmund, Bayern|chem|2
Jupp Heynckes|Bayern 2013|att|2
Udo Lattek|Bayern 1974|chem|1
Artur Jorge|Porto 1987|def|1
Guus Hiddink|PSV 1988|mid|1
Sir Bobby Robson|Barcelona 1997|chem|1
Rafael Benítez|Liverpool 2005|def|2
Frank Rijkaard|Barcelona 2006|att|2
Luis Enrique|Barcelona, PSG|att|3
Hansi Flick|Bayern 2020|att|2
Thomas Tuchel|Chelsea 2021|def|2
Arsène Wenger|Arsenal 2004|att|2
Diego Simeone|Atlético Madrid|def|2
Antonio Conte|Juventus, Chelsea|def|2
Massimiliano Allegri|Juventus|def|1
Simone Inzaghi|Inter 2024|mid|2
Unai Emery|Sevilla, Villarreal|mid|2
Mikel Arteta|Arsenal|def|1
Xabi Alonso|Leverkusen 2024|mid|2
Valeriy Lobanovskyi|Dynamo Kyiv 1986|mid|2
Oliver Kahn|Bayern|def|1|guest
Stefan Effenberg|Bayern|mid|1|guest
Torsten Frings|Werder Bremen|def|1|guest
Hasan Salihamidžić|Bayern|chem|1|guest
""".strip()


def _coach(line):
    name, known, style, tier, *guest = line.split("|")
    return {"name": name, "known": known, "style": style, "tier": int(tier), "guest": bool(guest)}


COACHES = [_coach(x) for x in _COACHES.splitlines()]
COACH_BY_NAME = {c["name"]: c for c in COACHES}

# Every slot: position, x (0 left - 100 right), y (0 own goal - 100 rival goal)
_BACK4 = [("GK", 50, 5), ("LB", 13, 28), ("CB", 37, 22), ("CB", 63, 22), ("RB", 87, 28)]
_BACK3 = [("GK", 50, 5), ("CB", 24, 23), ("CB", 50, 20), ("CB", 76, 23)]
_BACK5 = [("GK", 50, 5), ("LB", 9, 33), ("CB", 29, 22), ("CB", 50, 20), ("CB", 71, 22), ("RB", 91, 33)]
_F = {
    "4-3-3": _BACK4 + [("CM", 24, 52), ("CDM", 50, 45), ("CM", 76, 52), ("LW", 15, 78), ("ST", 50, 86), ("RW", 85, 78)],
    "4-4-2": _BACK4 + [("LM", 11, 56), ("CM", 37, 50), ("CM", 63, 50), ("RM", 89, 56), ("ST", 36, 84), ("ST", 64, 84)],
    "4-2-3-1": _BACK4 + [("CDM", 36, 44), ("CDM", 64, 44), ("LW", 14, 69), ("CAM", 50, 66), ("RW", 86, 69), ("ST", 50, 87)],
    "4-1-2-1-2": _BACK4 + [("CDM", 50, 41), ("CM", 23, 53), ("CM", 77, 53), ("CAM", 50, 66), ("ST", 34, 85), ("ST", 66, 85)],
    "4-2-4": _BACK4 + [("CM", 35, 50), ("CM", 65, 50), ("LW", 12, 78), ("ST", 37, 86), ("ST", 63, 86), ("RW", 88, 78)],
    "3-5-2": _BACK3 + [("LM", 9, 55), ("CM", 31, 53), ("CDM", 50, 43), ("CM", 69, 53), ("RM", 91, 55), ("ST", 36, 84), ("ST", 64, 84)],
    "3-4-3": _BACK3 + [("LM", 10, 53), ("CM", 37, 48), ("CM", 63, 48), ("RM", 90, 53), ("LW", 17, 78), ("ST", 50, 86), ("RW", 83, 78)],
    "5-3-2": _BACK5 + [("CM", 25, 54), ("CDM", 50, 45), ("CM", 75, 54), ("ST", 36, 84), ("ST", 64, 84)],
}
FORMATIONS = [{"name": n, "slots": [{"pos": p, "x": x, "y": y} for p, x, y in s]} for n, s in _F.items()]
FORMATION_SLOTS = {n: [p for p, _, _ in s] for n, s in _F.items()}

# Where the matches are played. It only changes how the game looks; the drawings are in templates/hermaniland.html (STAD).
STADIUMS = ["maracana", "azteca", "campnou", "bombonera", "wembley", "sansiro", "bernabeu", "meiland", "barrio", "luna", "random"]

"""Hermaniland: turns players_data.py into the players the game uses (id, positions, six stats)."""
import re
import unicodedata

from .players_data import PLAYERS

STATS = ("vel", "reg", "pas", "tir", "def", "fis")  # speed, dribbling, passing, shooting, defending, strength

# What each position is usually good at, compared with the player's overall
_BASE = {
    "GK":  (-42, -40, -22, -60, 0, -6),
    "CB":  (-12, -20, -14, -40, 2, 1),
    "LB":  (0, -7, -5, -22, -3, -6),
    "RB":  (0, -7, -5, -22, -3, -6),
    "CDM": (-13, -8, -3, -16, -1, -1),
    "CM":  (-10, -3, 1, -8, -13, -6),
    "CAM": (-7, 1, 1, -3, -38, -14),
    "LM":  (0, 0, -2, -7, -26, -10),
    "RM":  (0, 0, -2, -7, -26, -10),
    "LW":  (2, 2, -5, -4, -45, -15),
    "RW":  (2, 2, -5, -4, -45, -15),
    "ST":  (-3, -3, -14, 2, -48, -5),
}
_STYLE = {"V": 0, "R": 1, "P": 2, "T": 3, "D": 4, "F": 5}


def slug(name):
    plain = unicodedata.normalize("NFD", name.replace("ø", "o").replace("Ø", "O").replace("ß", "ss").replace("ð", "d"))
    plain = "".join(c for c in plain if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def _parse(line):
    name, pos, nat, club, era, ovr, style = [x.strip() for x in line.split("|")]
    pos, ovr = pos.split("/"), int(ovr)
    stats = [ovr + d for d in _BASE[pos[0]]]
    for letter, plus in zip(style, (7, 5)):
        stats[_STYLE[letter]] += plus
    stats = [max(12, min(99, s)) for s in stats]
    return {"id": slug(name), "name": name, "pos": pos, "nat": nat, "club": club, "era": era, "ovr": ovr,
            **dict(zip(STATS, stats))}


ALL = [_parse(x) for x in PLAYERS.splitlines() if x.strip()]
BY_ID = {p["id"]: p for p in ALL}

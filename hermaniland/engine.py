"""Hermaniland: the football rules. No web, no database, no clock: everything here can be tested alone.

A squad is a list of 11 player ids (None = empty), in the order of the formation's slots.
"""
import math

from .data import COACH_BY_NAME, FORMATION_SLOTS
from .players import ALL, BY_ID

GROUP = {"GK": "GK", "CB": "DEF", "LB": "DEF", "RB": "DEF", "CDM": "MID", "CM": "MID", "CAM": "MID", "LM": "MID",
         "RM": "MID", "LW": "FWD", "RW": "FWD", "ST": "FWD"}
LINE = {**GROUP, "LM": "WIDE", "RM": "WIDE"}
_NEAR = {frozenset(x): v for x, v in {
    ("LB", "LM"): .93, ("RB", "RM"): .93, ("LM", "LW"): .96, ("RM", "RW"): .96, ("LW", "RW"): .94, ("LM", "RM"): .93,
    ("LB", "RB"): .90, ("LB", "CB"): .87, ("RB", "CB"): .87, ("CDM", "CM"): .95, ("CDM", "CB"): .90, ("CM", "CAM"): .95,
    ("CDM", "CAM"): .88, ("CAM", "ST"): .90, ("LW", "ST"): .90, ("RW", "ST"): .90, ("CAM", "LW"): .89, ("CAM", "RW"): .89,
    ("CM", "LM"): .89, ("CM", "RM"): .89, ("CAM", "LM"): .88, ("CAM", "RM"): .88}.items()}
LEVELS = {"easy": (9.0, 0.0), "medium": (4.5, .6), "hard": (1.8, 1.1), "legend": (.4, 1.6)}  # how wrong, how much it values chemistry
MENTALITY = {"def": (.80, .74), "bal": (1.0, 1.0), "att": (1.22, 1.24)}  # own chances, rival's chances


def fit(player, slot):
    """1.0 in a position the player knows, less the further away it is."""
    if slot in player["pos"]:
        return 1.0
    if slot == "GK" or player["pos"][0] == "GK":
        return .35
    best = max((_NEAR.get(frozenset((p, slot)), 0) for p in player["pos"]), default=0)
    return best or (.80 if any(GROUP[p] == GROUP[slot] for p in player["pos"]) else .70)


def chemistry(squad, slots):
    """0 to 3 per player: teammates of the same club (1 each), country (0.5) and decade (0.2)."""
    ps = [BY_ID[x] if x else None for x in squad]
    out = []
    for i, p in enumerate(ps):
        if not p or fit(p, slots[i]) < .86:
            out.append(0)
            continue
        c = 0.0
        for j, q in enumerate(ps):
            if q and j != i:
                c += (q["club"] == p["club"]) + .5 * (q["nat"] == p["nat"]) + .2 * (q["era"] == p["era"])
        out.append(min(3, int(c + 1e-9)))
    return out


_W = {  # how much each slot weighs in attack, midfield, defence
    "CB": (.05, .10, 1.0), "LB": (.22, .30, .80), "RB": (.22, .30, .80), "CDM": (.15, .90, .60), "CM": (.35, 1.0, .28),
    "CAM": (.80, .85, .05), "LM": (.55, .70, .20), "RM": (.55, .70, .20), "LW": (.90, .30, .03), "RW": (.90, .30, .03),
    "ST": (1.0, .10, .02)}
_SHAPE = {"FWD": 3, "MID": 3, "DEF": 4}


def power(squad, formation, coach=None):
    """Attack, midfield, defence, goalkeeper, overall and chemistry of a team (also when it is not full yet)."""
    slots = FORMATION_SLOTS[formation]
    chem = chemistry(squad, slots)
    c = COACH_BY_NAME.get(coach or "")
    total = min(33, sum(chem) + (3 * c["tier"] if c and c["style"] == "chem" and any(squad) else 0))
    boost = 1 + .06 * total / 33
    acc = [[0.0, 0.0] for _ in range(3)]
    gk, ovr = 0.0, []
    for i, pid in enumerate(squad):
        if not pid:
            continue
        p, s = BY_ID[pid], slots[i]
        f = fit(p, s) * boost
        ovr.append(p["ovr"] * f)
        if s == "GK":
            gk = p["def"] * f if p["pos"][0] == "GK" else 30.0
            continue
        raw = (.5 * p["tir"] + .28 * p["reg"] + .22 * p["vel"], .5 * p["pas"] + .28 * p["reg"] + .22 * p["fis"],
               .62 * p["def"] + .25 * p["fis"] + .13 * p["vel"])
        for k in range(3):
            acc[k][0] += raw[k] * f * _W[s][k]
            acc[k][1] += _W[s][k]
    vals = [a / w if w else 0.0 for a, w in acc]
    if all(squad):  # more men in a line help that line
        n = {g: sum(1 for s in slots if GROUP[s] == g) for g in _SHAPE}
        for k, g in enumerate(("FWD", "MID", "DEF")):
            vals[k] += 1.3 * (n[g] - _SHAPE[g])
        if c and c["style"] != "chem":
            vals[("att", "mid", "def").index(c["style"])] += 1.2 * c["tier"]
    return {"att": round(vals[0], 1), "mid": round(vals[1], 1), "def": round(vals[2], 1), "gk": round(gk, 1),
            "ovr": round(sum(ovr) / len(ovr), 1) if ovr else 0, "chem": round(100 * total / 33), "links": chem}


def best_slot(player, squad, slots):
    free = [i for i, x in enumerate(squad) if not x]
    return max(free, key=lambda i: (fit(player, slots[i]), -i)) if free else None


def choose(squad, formation, taken, level, rng, pool=None):
    """The computer's pick: (player id, slot). pool limits the choice: {slot: [ids]} in card mode."""
    slots = FORMATION_SLOTS[formation]
    noise, love = LEVELS[level]
    best = None
    seen = set()
    for i, s in enumerate(slots):
        if squad[i] or (pool is None and s in seen):
            continue
        seen.add(s)
        # Positions with few good players left are worth filling first
        cands = [BY_ID[x] for x in pool[i]] if pool is not None else [p for p in ALL if p["id"] not in taken and s in p["pos"]]
        if not cands:
            cands = [p for p in ALL if p["id"] not in taken]
        cands = sorted(cands, key=lambda p: -p["ovr"] * fit(p, s))[:14]
        drop = cands[0]["ovr"] - cands[min(6, len(cands) - 1)]["ovr"]
        for p in cands:
            v = p["ovr"] * fit(p, s) + .35 * drop + rng.gauss(0, noise)
            if love:
                v += love * sum((q["club"] == p["club"]) + .5 * (q["nat"] == p["nat"]) for q in (BY_ID[x] for x in squad if x))
            if best is None or v > best[0]:
                best = (v, p["id"], i)
    return best[1], best[2]


def deal(slot, taken, rng, n=5):
    """Five cards for a position in card mode: one star, two good ones and two that may surprise."""
    c = sorted((p for p in ALL if p["id"] not in taken and slot in p["pos"]), key=lambda p: -p["ovr"])
    if len(c) <= n:
        return [p["id"] for p in c]
    a, b = max(3, len(c) // 6), max(6, len(c) // 2)
    if n < 5:  # replacing cards that somebody else took
        return [p["id"] for p in rng.sample(c[:b], n)]
    out = rng.sample(c[:a], 1) + rng.sample(c[a:b], min(2, b - a))
    rest = [p for p in c if p not in out]
    out += rng.sample(rest, n - len(out))
    return [p["id"] for p in sorted(out, key=lambda p: -p["ovr"])]


def arrange(squad, formation, coach=None):
    """Same players, better places: swaps pairs while the team improves."""
    squad = list(squad)

    def score(s):
        p = power(s, formation, coach)
        return p["att"] + p["mid"] + p["def"] + p["gk"] + p["ovr"]
    now, better = score(squad), True
    while better:
        better = False
        for i in range(11):
            for j in range(i + 1, 11):
                squad[i], squad[j] = squad[j], squad[i]
                s = score(squad)
                if s > now + .05:
                    now, better = s, True
                else:
                    squad[i], squad[j] = squad[j], squad[i]
    return squad


# ── Matches ──────────────────────────────────────────────────────────────────

_SCORE = {"ST": 10, "LW": 6, "RW": 6, "CAM": 5, "LM": 3, "RM": 3, "CM": 2.4, "CDM": 1.1, "LB": .7, "RB": .7, "CB": .8, "GK": 0}
_ASSIST = {"ST": 3, "LW": 6, "RW": 6, "CAM": 8, "LM": 5, "RM": 5, "CM": 4.5, "CDM": 2, "LB": 2.5, "RB": 2.5, "CB": .6, "GK": .1}


def _weighted(rng, items):
    return rng.choices([x for x, _ in items], [max(w, .0001) for _, w in items])[0]


def play(a, b, rng, knockout=False):
    """One match, minute by minute. a and b: {"id","squad","formation","coach","mentality"}.
    Events: m minute, t kind, s side (0 or 1), p player, a assist, v wording variant."""
    side = [a, b]
    slots = [FORMATION_SLOTS[x["formation"]] for x in side]
    pw = [power(x["squad"], x["formation"], x.get("coach")) for x in side]
    men = [[(BY_ID[p], slots[k][i]) for i, p in enumerate(side[k]["squad"])] for k in (0, 1)]
    ment = [MENTALITY[x.get("mentality") or "bal"] for x in side]
    down = [1.0, 1.0]
    marks = [{p["id"]: 6.2 + rng.gauss(0, .35) for p, _ in m} for m in men]
    out = [[False] * 11, [False] * 11]
    booked, ev, score, shots, target = [set(), set()], [], [0, 0], [0, 0], [0, 0]

    def rate(k):
        o = 1 - k
        gap = (.62 * pw[k]["att"] + .38 * pw[k]["mid"]) - (.55 * pw[o]["def"] + .30 * pw[o]["mid"] + .15 * pw[o]["gk"])
        return .125 * math.exp(gap / 15) * ment[k][0] * ment[o][1] * down[k] / down[o]

    def minute(m):
        for k in (0, 1):
            if rng.random() >= min(.45, rate(k)):
                continue
            o = 1 - k
            on = [(p, s) for i, (p, s) in enumerate(men[k]) if not out[k][i]]
            keeper = men[o][0][0]
            shots[k] += 1
            if rng.random() < .017:  # penalty
                taker = max((p for p, _ in on), key=lambda p: p["tir"])
                good = rng.random() < .80 - (pw[o]["gk"] - 88) * .006
                target[k] += 1
                ev.append({"m": m, "t": "pen" if good else "penmiss", "s": k, "p": taker["id"], "v": rng.randrange(3)})
                score[k] += good
                marks[k][taker["id"]] += .8 if good else -.7
                marks[o][keeper["id"]] += -.1 if good else 1.0
                continue
            shooter = _weighted(rng, [(p, _SCORE[s] * (p["tir"] / 80) ** 3) for p, s in on])
            maker = _weighted(rng, [(p, _ASSIST[s] * (p["pas"] / 80) ** 3 if p is not shooter else 0) for p, s in on])
            q = min(.6, rng.choice((.05, .07, .09, .12, .30)) * math.exp((shooter["tir"] - 86) / 28 - (pw[o]["gk"] - 88) / 22))
            v = rng.randrange(5)
            if rng.random() < q:
                score[k] += 1
                target[k] += 1
                alone = rng.random() < .22
                ev.append({"m": m, "t": "goal", "s": k, "p": shooter["id"], "a": None if alone else maker["id"], "v": v})
                marks[k][shooter["id"]] += 1.0
                if not alone:
                    marks[k][maker["id"]] += .6
                for p, s in men[o]:
                    if GROUP[s] in ("GK", "DEF"):
                        marks[o][p["id"]] -= .22
            else:
                kind = _weighted(rng, [("save", 38), ("miss", 44), ("block", 13), ("post", 5)])
                target[k] += kind == "save"
                if kind == "save":
                    marks[o][keeper["id"]] += .22
                ev.append({"m": m, "t": kind, "s": k, "p": shooter["id"],
                           "a": keeper["id"] if kind == "save" else maker["id"], "v": v})
        if rng.random() < .034:
            k = rng.randrange(2)
            pool = [(i, _W[s][2] + .1) for i, (p, s) in enumerate(men[k]) if s != "GK" and not out[k][i]]
            i = _weighted(rng, pool)
            pid = men[k][i][0]["id"]
            red = pid in booked[k] and rng.random() < .5 or rng.random() < .02
            if red:
                out[k][i] = True
                down[k] *= .84
                marks[k][pid] -= 1.5
                ev.append({"m": m, "t": "red", "s": k, "p": pid, "v": 0})
            elif pid not in booked[k]:
                booked[k].add(pid)
                marks[k][pid] -= .3
                ev.append({"m": m, "t": "yellow", "s": k, "p": pid, "v": rng.randrange(2)})

    for m in range(1, 91):
        minute(m)
    et, pens = False, None
    if knockout and score[0] == score[1]:
        et = True
        for m in range(91, 121):
            minute(m)
        if score[0] == score[1]:
            pens = _shootout(men, out, pw, rng)
    win = None
    if score[0] != score[1]:
        win = int(score[1] > score[0])
    elif pens:
        win = int(pens["score"][1] > pens["score"][0])
    for k in (0, 1):
        for p, s in men[k]:
            if win == k:
                marks[k][p["id"]] += .3
            if score[1 - k] == 0 and GROUP[s] in ("GK", "DEF"):
                marks[k][p["id"]] += .5
            marks[k][p["id"]] = round(max(3.0, min(10.0, marks[k][p["id"]])), 1)
    poss = 50 + (pw[0]["mid"] - pw[1]["mid"]) * 1.1 + rng.gauss(0, 3)
    best = max(((v, p, k) for k in (0, 1) for p, v in marks[k].items()), key=lambda x: (x[0], x[2] == win))
    return {"a": a["id"], "b": b["id"], "score": score, "pens": pens, "et": et, "win": win, "events": ev,
            "shots": shots, "target": target, "poss": round(max(25, min(75, poss))), "marks": marks,
            "mvp": {"p": best[1], "s": best[2], "r": best[0]}}


def _shootout(men, out, pw, rng):
    takers = [sorted((p for i, (p, s) in enumerate(men[k]) if not out[k][i] and s != "GK"), key=lambda p: -p["tir"]) for k in (0, 1)]
    kicks, sc = [], [0, 0]
    first = rng.randrange(2)
    n = 0
    while True:
        for turn in (0, 1):
            k = first if turn == 0 else 1 - first
            p = takers[k][n % len(takers[k])]
            good = rng.random() < max(.55, min(.92, .76 + (p["tir"] - 84) * .006 - (pw[1 - k]["gk"] - 88) * .008))
            sc[k] += good
            kicks.append({"s": k, "p": p["id"], "ok": good})
            if n < 5:  # stop when it can't be caught any more
                left = [5 - sum(1 for x in kicks if x["s"] == j) for j in (0, 1)]
                if sc[0] > sc[1] + left[1] or sc[1] > sc[0] + left[0]:
                    return {"score": sc, "kicks": kicks}
        n += 1
        if n >= 5 and sc[0] != sc[1]:
            return {"score": sc, "kicks": kicks}


# ── Tournaments ──────────────────────────────────────────────────────────────

def table(ids, matches):
    rows = {i: {"id": i, "pj": 0, "g": 0, "e": 0, "p": 0, "gf": 0, "gc": 0, "pts": 0} for i in ids}
    for m in matches:
        for k, me in enumerate((m["a"], m["b"])):
            r, mine, his = rows[me], m["score"][k], m["score"][1 - k]
            r["pj"] += 1
            r["gf"] += mine
            r["gc"] += his
            r["g" if mine > his else "p" if mine < his else "e"] += 1
            r["pts"] += 3 if mine > his else 1 if mine == his else 0
    return sorted(rows.values(), key=lambda r: (-r["pts"], -(r["gf"] - r["gc"]), -r["gf"], ids.index(r["id"])))


def _pairs(ids):
    """Everyone against everyone, in rounds (circle method)."""
    ids = list(ids) + ([None] if len(ids) % 2 else [])
    n, rounds = len(ids), []
    for r in range(n - 1):
        rounds.append([(ids[i], ids[n - 1 - i]) if (r + i) % 2 else (ids[n - 1 - i], ids[i]) for i in range(n // 2)
                       if ids[i] is not None and ids[n - 1 - i] is not None])
        ids = [ids[0], ids[-1]] + ids[1:-1]
    return rounds


def tournament(teams, mode, rng):
    """Plays everything at once. Returns {"mode","rounds":[{"key","matches","bye"}],"champion","table","scorers","mvp"}."""
    by = {t["id"]: t for t in teams}
    ids = [t["id"] for t in teams]
    rng.shuffle(ids)
    rounds = []
    if mode == "league":
        legs = _pairs(ids)
        if len(ids) == 2:
            legs = legs + [[(b, a) for a, b in legs[0]]]
        for n, r in enumerate(legs):
            rounds.append({"key": "day", "n": n + 1, "matches": [play(by[a], by[b], rng) for a, b in r], "bye": []})
        t = table(ids, [m for r in rounds for m in r["matches"]])
        champ = t[0]["id"]

        def same(x):
            return x["pts"], x["gf"] - x["gc"], x["gf"]
        if same(t[0]) == same(t[1]):  # a perfect tie at the top is settled on the pitch
            m = play(by[t[0]["id"]], by[t[1]["id"]], rng, True)
            rounds.append({"key": "playoff", "n": 1, "matches": [m], "bye": []})
            champ = (m["a"], m["b"])[m["win"]]
            t.sort(key=lambda r: r["id"] != champ)
    else:
        t, alive = None, ids
        while len(alive) > 1:
            size = 2 ** math.ceil(math.log2(len(alive)))
            byes = alive[:size - len(alive)]
            rest = alive[size - len(alive):]
            ms = [play(by[rest[i]], by[rest[i + 1]], rng, True) for i in range(0, len(rest), 2)]
            rounds.append({"key": {2: "final", 4: "semi", 8: "quarter"}[size], "n": 1, "matches": ms, "bye": byes})
            winners = [(m["a"], m["b"])[m["win"]] for m in ms]
            # Teams that waited are spread out so they don't only meet each other
            alive = []
            while byes or winners:
                if byes:
                    alive.append(byes.pop(0) if isinstance(byes, list) else None)
                if winners:
                    alive.append(winners.pop(0))
            rounds[-1]["bye"] = [i for i in alive if i not in [x for m in ms for x in (m["a"], m["b"])]]
        champ = alive[0]
    goals, assists, marks = {}, {}, {}
    for r in rounds:
        for m in r["matches"]:
            tid = (m["a"], m["b"])
            for e in m["events"]:
                if e["t"] in ("goal", "pen"):
                    goals[(e["p"], tid[e["s"]])] = goals.get((e["p"], tid[e["s"]]), 0) + 1
                    if e.get("a"):
                        assists[(e["a"], tid[e["s"]])] = assists.get((e["a"], tid[e["s"]]), 0) + 1
            for k in (0, 1):
                for p, v in m["marks"][k].items():
                    marks.setdefault((p, tid[k]), []).append(v)
    scorers = sorted(goals.items(), key=lambda x: (-x[1], -assists.get(x[0], 0), x[0]))[:8]
    most = max(len(v) for v in marks.values())
    mvp = max(marks.items(), key=lambda x: (sum(x[1]) / len(x[1]) if len(x[1]) * 2 >= most else 0, x[0][1] == champ))
    return {"mode": mode, "rounds": rounds, "champion": champ, "table": t,
            "scorers": [{"p": p, "t": tm, "g": g, "a": assists.get((p, tm), 0)} for (p, tm), g in scorers],
            "mvp": {"p": mvp[0][0], "t": mvp[0][1], "r": round(sum(mvp[1]) / len(mvp[1]), 1)}}

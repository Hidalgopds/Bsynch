"""Hermaniland: player list, football rules, rooms and turns, saving, and what each person may see.
Run:  python tests/test_hermaniland.py"""
import collections
import json
import random

from harness import *  # noqa: F401,F403
from hermaniland import engine as E
from hermaniland.data import COACHES, FORMATION_SLOTS, FORMATIONS, STADIUMS
from hermaniland.players import ALL, BY_ID
from hermaniland.rooms import Rooms

seed()
UNIQUE["hermaniland_rooms"] = [("code",)]
DB["hermaniland_rooms"], DB["hermaniland_results"] = [], []

# ── the list ──
check("no repeated players", len(BY_ID) == len(ALL) and len({p["name"] for p in ALL}) == len(ALL))
check("no numbered or empty names", not [p for p in ALL if "#" in p["name"] or not p["name"] or not p["club"]])
check("every position is a real one", all(x in E.GROUP for p in ALL for x in p["pos"]))
check("goalkeepers only keep goal", all(p["pos"] == ["GK"] for p in ALL if "GK" in p["pos"]))
check("stats in range", all(12 <= p[k] <= 99 for p in ALL for k in ("vel", "reg", "pas", "tir", "def", "fis")))
known = {"lionel-messi": "RW", "neymar": "LW", "gianluigi-buffon": "GK", "paolo-maldini": "LB", "ronaldo-nazario": "ST"}
check("famous players are where they belong", all(BY_ID[k]["pos"][0] == v for k, v in known.items()))
n = collections.Counter(x for p in ALL for x in p["pos"])
need = {pos: max(s.count(pos) for s in FORMATION_SLOTS.values()) * 8 for pos in E.GROUP}
check("enough players for 8 teams in every position", all(n[k] >= need[k] for k in need))
check("formations have 11 places and one goalkeeper", all(len(s) == 11 and s.count("GK") == 1 for s in FORMATION_SLOTS.values()))
check("coaches are not repeated", len({c["name"] for c in COACHES}) == len(COACHES) >= 60)

# ── the rules ──
messi, buffon = BY_ID["lionel-messi"], BY_ID["gianluigi-buffon"]
check("a player is worth most in his position", E.fit(messi, "RW") == 1 > E.fit(messi, "CB") > E.fit(messi, "GK"))
check("a goalkeeper can't play up front", E.fit(buffon, "ST") < .5)
barca = ["marc-andre-ter-stegen", "jordi-alba", "gerard-pique", "carles-puyol", "dani-alves", "andres-iniesta", "sergio-busquets",
         "xavi", "neymar", "luis-suarez", "lionel-messi"]
mixed = ["lev-yashin", "nuno-mendes", "elias-figueroa", "hong-myung-bo", "cafu", "abedi-pele", "roy-keane", "josef-masopust",
         "luis-diaz", "ali-daei", "tom-finney"]
pb, pm = E.power(barca, "4-3-3"), E.power(mixed, "4-3-3")
check("teammates give chemistry", pb["chem"] > 80 and pm["chem"] < 20)
check("empty team doesn't break", E.power([None] * 11, "4-3-3")["ovr"] == 0)
upside = barca[::-1]
check("wrong places make a team worse, arranging fixes it", E.power(upside, "4-3-3")["ovr"] < pb["ovr"] - 10
      and E.power(E.arrange(upside, "4-3-3"), "4-3-3")["ovr"] >= pb["ovr"] - 2)


def squads(levels, rng):
    taken, ts = set(), [{"id": f"t{i}", "squad": [None] * 11, "formation": rng.choice(FORMATIONS)["name"], "coach": None, "lv": x}
                        for i, x in enumerate(levels)]
    for r in range(11):
        for t in ts[::-1] if r % 2 else ts:
            p, s = E.choose(t["squad"], t["formation"], taken, t["lv"], rng)
            t["squad"][s] = p
            taken.add(p)
    return ts


rng, wins, goals, played, told = random.Random(7), collections.Counter(), 0, 0, True
for _ in range(40):
    ts = squads(["easy", "legend"], rng)
    for _ in range(6):
        m = E.play(ts[0], ts[1], rng)
        wins[m["win"]] += 1
        goals += sum(m["score"])
        played += 1
        told = told and sum(e["t"] in ("goal", "pen") for e in m["events"]) == sum(m["score"])
check("score matches the goals told", told)
check("the legend computer beats the easy one more often", wins[1] > wins[0] * 1.3)
check("goals per match look like football", 2 < goals / played < 4.5)
for size in range(2, 9):
    for mode in ("league", "cup"):
        ts = squads(["medium"] * size, rng)
        cup = E.tournament(ts, mode, rng)
        ms = [m for r in cup["rounds"] for m in r["matches"]]
        ok = cup["champion"] in {t["id"] for t in ts}
        if mode == "cup":
            ok = ok and len(ms) == size - 1 and all(m["win"] is not None for m in ms)
        else:
            days = sum(len(r["matches"]) for r in cup["rounds"] if r["key"] == "day")
            ok = ok and days == (2 if size == 2 else size * (size - 1) // 2) and cup["table"][0]["id"] == cup["champion"]
        check(f"{mode} with {size} teams has one champion", ok)

# ── rooms: several people, with a clock the test moves by hand ──
now = {"t": 1000.0}
R = Rooms(clock=lambda: now["t"], pace=1, rng=random.Random(3))


def fails(key, code, tok, action, data=None):
    try:
        R.act(code, tok, action, data or {})
    except A._HmError as e:
        return e.key == key
    return False


room, a = R.create({"name": "Ana", "team": "Rojos", "size": 3, "secs": 5, "level": "hard"})
C, ta = room["code"], a["token"]
_, b = R.join(C, {"name": "<img src=x onerror=alert(1)>", "team": "rojos"})
tb = b["token"]
check("times have a minimum", room["cfg"]["secs"] == 20)
check("names lose their tags and teams don't repeat", "<" not in b["name"] and b["team"].lower() != "rojos")
v = R.look(C, tb)
check("nobody receives another's secret", ta not in json.dumps(v) and tb not in json.dumps(v))
g = R.look(C, "wrong")
check("a visitor sees no names", g["guest"] and "teams" not in g and "Ana" not in json.dumps(g))
check("a visitor can't act", fails("not_in_room", C, "wrong", "start"))
check("only the admin starts", fails("only_admin", C, tb, "start"))
check("internal functions can't be called", fails("bad_action", C, ta, "tick") and fails("bad_action", C, ta, "__init__"))
v = R.act(C, ta, "start", {})
check("missing seats go to the computer", len(v["teams"]) == 3 and v["teams"][2]["ai"] and v["status"] == "setup")
check("formation must exist", fails("bad_setup", C, ta, "setup", {"formation": "9-9-9", "coach": COACHES[0]["name"]}))
free = [c["name"] for c in COACHES if c["name"] != v["teams"][2]["coach"]]
R.act(C, ta, "setup", {"formation": "4-3-3", "coach": free[0]})
check("a coach works for one team only", fails("coach_taken", C, tb, "setup", {"formation": "4-4-2", "coach": free[0]}))
v = R.act(C, tb, "setup", {"formation": "4-4-2", "coach": free[1]})
check("the draft opens when everyone is ready", v["status"] == "draft")
tok = {v["teams"][0]["id"]: ta, v["teams"][1]["id"]: tb}
order, guard, expired = [], 0, 0
while room["status"] == "draft" and guard < 200:
    guard += 1
    turn = R._turn_id(room)
    if turn not in tok:
        now["t"] += 1.1
        R.look(C, ta)
        order.append(turn)
        continue
    if room["pick"] < 6:
        other = tb if tok[turn] == ta else ta
        loose = next(p["id"] for p in ALL if p["id"] not in room["taken"])
        check("out of turn is refused", fails("not_turn", C, other, "pick", {"player": "pele"}))
        if room["taken"]:
            check("a taken player is refused", fails("taken", C, tok[turn], "pick", {"player": room["taken"][0]}))
        check("odd data is refused", fails("no_player", C, tok[turn], "pick", {"player": ["x"]})
              and fails("bad_slot", C, tok[turn], "pick", {"player": loose, "slot": 99}))
    order.append(turn)
    if room["pick"] > 8 and not expired:  # time runs out: the computer picks, once, however many screens are open
        expired, was = 1, room["pick"]
        for _ in range(2):
            now["t"] += 10.1
            R.look(C, ta)
            R.look(C, tb)
        check("a turn that runs out is played once", room["pick"] == was + 1)
        continue
    pid = next(p["id"] for p in sorted(ALL, key=lambda p: -p["ovr"]) if p["id"] not in room["taken"])
    R.act(C, tok[turn], "auto" if room["pick"] % 2 else "pick", {"player": pid})
check("the time-out case was exercised", expired == 1)
check("draft is a snake", order[:3] == order[3:6][::-1])
check("everyone ends with 11 different players", room["status"] == "review" and len(set(room["taken"])) == 33
      and all(all(t["squad"]) for t in room["teams"]))
deadline = room["deadline"]
now["t"] += 5000
R.look(C, ta)
check("a room nobody looks at waits", room["status"] == "review" and room["deadline"] == deadline + 5000)
out, new = a["squad"][10], next(p["id"] for p in ALL if p["id"] not in room["taken"])
R.act(C, ta, "swap", {"slot": 10, "player": new})
check("one change: the old player is free again", a["squad"][10] == new and out not in room["taken"])
check("a second change is refused", fails("no_swaps", C, ta, "swap", {"slot": 9, "player": out}))
R.act(C, ta, "ready", {"mentality": "att"})
check("tactics stay secret until kick-off", "mentality" not in R.look(C, tb)["teams"][0])
v = R.act(C, tb, "ready", {"mentality": "nonsense"})
check("matches start when all are ready", v["status"] == "matches" and v["teams"][1]["mentality"] == "bal")
check("later rounds are not revealed", len(v["cup"]["rounds"]) < len(room["cup"]["rounds"]) and "champion" not in v["cup"])
check("only the admin skips", fails("only_admin", C, tb, "skip"))
first = json.dumps(room["cup"]["rounds"][0]["matches"])
for _ in range(12):
    if room["status"] == "matches":
        R.act(C, ta, "skip", {})
        now["t"] += .1
        R.look(C, ta)
va, vb = R.look(C, ta), R.look(C, tb)
check("everyone sees the same result, always", va["status"] == "done" and va["cup"] == vb["cup"] == R.look(C, ta)["cup"]
      and json.dumps(room["cup"]["rounds"][0]["matches"]) == first)
check("champion gets a title", sum(t["titles"] for t in room["teams"]) == 1)
v = R.act(C, ta, "rematch", {})
check("rematch keeps the people and empties the teams", v["status"] == "setup" and len(v["teams"]) == 3 and not v["taken"]
      and not any(any(t["squad"]) for t in v["teams"]) and sum(t["titles"] for t in v["teams"]) == 1)
R.act(C, tb, "leave", {})
check("the computer covers for who leaves", b["ai"] and b["sub"] and b["ready"])
R.act(C, tb, "back", {})
check("and gives the team back", not b["ai"] and not b["sub"])
R.act(C, ta, "force", {})
for _ in range(11):
    now["t"] += 10
    R.look(C, tb)
check("an absent admin is replaced", room["admin"] == b["id"])
R.act(C, tb, "pause", {})
p = room["pick"]
for _ in range(20):
    now["t"] += 10
    R.look(C, tb)
check("pause stops the clock", room["pick"] == p and fails("paused", C, tb, "auto"))

# ── letting a player go, and the stadium ──
room, a = R.create({"name": "Ana", "team": "Uno", "size": 2, "secs": 60, "stadium": "luna"})
C, ta = room["code"], a["token"]
_, b = R.join(C, {"name": "Leo", "team": "Dos"})
tb = b["token"]
check("the stadium is saved", R.look(C, ta)["cfg"]["stadium"] == "luna")
check("an invented stadium is ignored", R.act(C, ta, "config", {"stadium": "<b>"})["cfg"]["stadium"] == "luna")
room["cfg"].pop("stadium")
check("a room from before stadiums still works", R.act(C, ta, "config", {"size": 2})["cfg"]["stadium"] == STADIUMS[0])
page = open("templates/hermaniland.html", encoding="utf-8").read()
check("every stadium has its drawing", all(f"\n{x}:{{n:" in page for x in STADIUMS if x != "random"))
R.act(C, ta, "start", {})
R.act(C, ta, "force", {})
tk = {a["id"]: ta, b["id"]: tb}


def turn_auto():
    R.act(C, tk[R._turn_id(room)], "auto", {})


for _ in range(4):
    turn_auto()
me, other = (a, b) if R._turn(room) is a else (b, a)
slot = next(i for i, x in enumerate(other["squad"]) if x)
gone, was = other["squad"][slot], room["pick"]
v = R.act(C, other["token"], "drop", {"slot": slot})
check("a player can be let go outside your turn", gone not in room["taken"] and other["squad"][slot] is None and v["drops"] == 2 and room["pick"] == was)
check("an empty place can't be let go", fails("bad_slot", C, other["token"], "drop", {"slot": slot}))
R.act(C, me["token"], "pick", {"player": gone})
check("another team can take him", gone in me["squad"])
while R._turn(room) is not other:
    turn_auto()
was = room["pick"]
turn_auto()
check("the turn goes on while a place is owed", room["pick"] == was and R._turn(room) is other)
turn_auto()
check("and ends when it is filled", room["pick"] == was + 1)
while R._turn(room) is not me:
    turn_auto()
s1 = next(i for i, x in enumerate(me["squad"]) if x)
R.act(C, me["token"], "drop", {"slot": s1})
was = room["pick"]
now["t"] += 15
R.look(C, ta)
now["t"] += 15
R.look(C, ta)
for _ in range(3):
    now["t"] += 15
    R.look(C, ta)
check("if time runs out the computer fills every owed place", room["pick"] == was + 1 and sum(map(bool, me["squad"])) == was // 2 + 1)
for _ in range(2):
    R.act(C, me["token"], "drop", {"slot": next(i for i, x in enumerate(me["squad"]) if x)})
check("three at most", fails("no_drops", C, me["token"], "drop", {"slot": next(i for i, x in enumerate(me["squad"]) if x)}))
for _ in range(60):
    if room["status"] != "draft":
        break
    if room["pick"] == 21:
        through = next(t for t in room["teams"] if t["id"] != R._turn_id(room))
        check("nobody can let a player go without a turn left", fails("no_turns", C, through["token"], "drop", {"slot": 0}))
    turn_auto()
check("everyone still ends with 11 different players", room["status"] == "review" and len(set(room["taken"])) == len(room["taken"]) == 22
      and all(all(t["squad"]) for t in room["teams"]) and set(room["taken"]) == {p for t in room["teams"] for p in t["squad"]})
check("no letting go after the draft", fails("wrong_moment", C, ta, "drop", {"slot": 0}))

# ── card mode ──
room, a = R.create({"name": "Leo", "size": 2, "mode": "cards", "level": "legend", "cup": "cup"})
C, ta = room["code"], a["token"]
R.act(C, ta, "start", {})
R.act(C, ta, "force", {})
for _ in range(60):
    if room["status"] != "draft":
        break
    if R._turn(room) is not a:
        now["t"] += 1.1
        R.look(C, ta)
        continue
    slot = a["squad"].index(None)
    five = R.act(C, ta, "offer", {"slot": slot})["offers"][str(slot)]
    if slot == 0:
        check("five cards of the right position", len(five) == 5 and all(BY_ID[x]["pos"] == ["GK"] for x in five))
        check("the same five if reopened", five == R.act(C, ta, "offer", {"slot": slot})["offers"]["0"])
        off = next(p["id"] for p in ALL if p["id"] not in room["taken"] and p["id"] not in five)
        check("a card that wasn't dealt is refused", fails("not_offered", C, ta, "pick", {"slot": slot, "player": off}))
    R.act(C, ta, "pick", {"slot": slot, "player": five[0]})
check("card draft ends complete", room["status"] == "review" and all(all(t["squad"]) for t in room["teams"]))

# ── through the web, with the database ──
A.HERMANILAND.pace = 0
own, anon = as_user("owner@example.com"), client()
check("the screen opens for anyone", anon.get("/hermaniland").status_code == 200)
check("the owner's home shows the Hermaniland tile", "hermaniland" in own.get("/api/me/hubs").json["preview"])
check("no one else's home shows it",
      all("hermaniland" not in str(cl.get("/api/me/hubs").json) for cl in (anon, as_user("Hana"), as_user("Mia"), as_user("Newbie"))))
check("the tile starts hidden", 'href="/hermaniland" class="tile" id="tile-hermaniland" style="display:none"' in own.get("/home").get_data(as_text=True))
d = anon.get("/api/hermaniland/data").json
check("data for the screen", len(d["players"]) == len(ALL) and d["coaches"] and d["formations"] and d["colors"])


def web(cl, code, tok, action=None, body=None):
    h = {"X-Hermaniland-Token": tok}
    u = f"/api/hermaniland/rooms/{code}"
    return cl.post(f"{u}/{action}", json=body or {}, headers=h) if action else cl.get(u, headers=h)


def whole_game(cl, restart=False):
    r = cl.post("/api/hermaniland/rooms", json={"name": "Uno", "team": "Equipo Uno", "size": 2, "cup": "cup", "speed": "fast"})
    code, tok = r.json["code"], r.json["token"]
    web(cl, code, tok, "start")
    web(cl, code, tok, "force")
    for i in range(30):
        s = web(cl, code, tok).json
        if s["status"] != "draft":
            break
        if restart and i == 4:
            A.HERMANILAND.games.clear()  # the server restarts in the middle of the draft
            check("a restart loses nothing", web(cl, code, tok).json["taken"] == s["taken"] and len(s["taken"]) > 3)
        web(cl, code, tok, "auto")
    web(cl, code, tok, "ready", {"mentality": "bal"})
    for _ in range(4):
        web(cl, code, tok, "skip")
    return code, tok, web(cl, code, tok).json


code, tok, s = whole_game(own, restart=True)
check("a whole game through the web", s["status"] == "done" and s["cup"]["champion"])
check("the family's game is remembered once", len(DB["hermaniland_results"]) == 1 and DB["hermaniland_results"][0]["scope"] == "main")
check("the family sees its history", len(own.get("/api/hermaniland/history").json["games"]) == 1)
whole_game(anon)
check("a visitor's game is not remembered", len(DB["hermaniland_results"]) == 1)
for who, cl in (("visitor", anon), ("Hicons user", as_user("Mia"))):
    check(f"{who} can't see the family's history", cl.get("/api/hermaniland/history").json == {"family": False, "games": []})
check("unknown room is 404", web(anon, "ZZZZ", "x").status_code == 404 and web(anon, "a'b", "x").status_code == 404)
check("a wrong token is refused", web(anon, code, "nope", "rematch").status_code == 403)
check("odd bodies don't break it", anon.post("/api/hermaniland/rooms", data="[1", content_type="application/json").status_code == 201
      and anon.post("/api/hermaniland/rooms", json={"size": {"a": 1}, "mode": [1], "name": 5, "color": []}).status_code == 201)
A._ip_hits.clear()
codes = [anon.post("/api/hermaniland/rooms", json={}).status_code for _ in range(42)]
check("too many rooms from one place are refused", codes[0] == 201 and codes[-1] == 429)
A._ip_hits.clear()

# ── before the SQL is run, the game works from memory ──
real = A.requests.post
A.requests.post = lambda *a, **k: Resp({"message": "relation does not exist"}, 404)
check("the game works without its tables", whole_game(anon)[2]["status"] == "done")
A.requests.post = real
check("history says it isn't saving", own.get("/api/hermaniland/history").json == {"family": True, "games": [], "saved": False})
A._hm_state["off_until"] = 0

done("hermaniland")

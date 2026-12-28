"""Hermaniland: rooms, turns and clocks. The server decides everything; the screen only shows it.

lobby -> setup (formation, coach) -> draft (11 turns each) -> review (one change, tactics) -> matches -> done
There is no background job: every request first runs _tick(), which plays the computer's turns and the ones that
ran out of time. If nobody looks at a room for a while (or the server restarts), its clock waits for them.

A room is a plain dict that fits in JSON, so it can be saved and loaded as it is (store: see app.py).
Each person holds a secret token. It is never sent to the others: they only see the public ids t1, t2...
"""
import re
import secrets
import threading
import time

from . import engine as E
from .data import COACH_BY_NAME, COACHES, FORMATION_SLOTS, STADIUMS
from .players import BY_ID

CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # without 0/O and 1/I, which people mix up
COLORS = ["#22c55e", "#ef4444", "#3b82f6", "#f59e0b", "#a855f7", "#ec4899", "#14b8a6", "#e2e8f0"]
AI_TEAMS = ["Robo FC", "Los Bits", "Atlético Algoritmo", "Deportivo Chip", "Real Circuito", "Sporting Byte", "Inter Neto", "Unión Pixel"]
REVIEW_SECS = 120
AWAY = 20        # seconds without a visit before a room's clock waits
BREAK = 9        # pause between match rounds
SPEED = {"fast": 22, "normal": 45, "slow": 80}  # seconds a match lasts on screen
MAX_ROOMS = 400
DROPS = 3         # players each team may let go during the draft


class GameError(Exception):
    def __init__(self, key, status=400):
        super().__init__(key)
        self.key, self.status = key, status


def clean(text, size, fallback):
    text = re.sub(r"[\x00-\x1f\x7f<>]", "", str(text or ""))
    return re.sub(r"\s+", " ", text).strip()[:size] or fallback


def _one_of(value, options, fallback):
    return value if isinstance(value, str) and value in options else fallback


def _int(value, low, high, fallback):
    try:
        return max(low, min(high, int(value)))
    except (TypeError, ValueError, OverflowError):
        return fallback


class Rooms:
    def __init__(self, load=None, save=None, finished=None, clock=time.time, pace=1.3, rng=None):
        self.games, self.seen = {}, {}
        self.load, self.save, self.finished = load, save, finished
        self.clock, self.pace = clock, pace
        self.rng = rng or secrets.SystemRandom()
        self.lock = threading.RLock()

    # ── finding rooms and people ──
    def room(self, code):
        code = str(code or "").upper()
        if not re.fullmatch(r"[A-Z0-9]{4}", code):
            raise GameError("no_room", 404)
        with self.lock:
            if code in self.games:
                return self.games[code]
        found = self.load(code) if self.load else None  # outside the lock: the database may be slow
        with self.lock:
            if code not in self.games:
                if not found:
                    raise GameError("no_room", 404)
                self.games[code] = found
            return self.games[code]

    @staticmethod
    def who(room, token):
        token = str(token or "").encode()
        return next((t for t in room["teams"] if token and t["token"] and secrets.compare_digest(t["token"].encode(), token)), None)

    @staticmethod
    def _team(room, tid):
        return next((t for t in room["teams"] if t["id"] == tid), None)

    def _changed(self, room):
        room["v"] += 1
        if self.save:
            self.save(room)

    def _cleanup(self):
        now = self.clock()
        for c in [c for c, r in self.games.items() if now - r["last"] > 6 * 3600]:
            self.games.pop(c, None)
        if len(self.games) >= MAX_ROOMS:
            raise GameError("busy", 503)

    @staticmethod
    def _blank():
        return {"formation": None, "coach": None, "ready": False, "squad": [None] * 11, "mentality": "bal", "swaps": 1, "drops": DROPS, "offers": {}}

    def _new_team(self, room, name, team, color=None, ai=None):
        used = {t["color"] for t in room["teams"]}
        if color not in COLORS or color in used:
            color = next((c for c in COLORS if c not in used), COLORS[0])
        room["count"] += 1
        taken = {t["team"].lower() for t in room["teams"]}
        base, k = team, 2
        while team.lower() in taken:
            team, k = f"{base[:20]} {k}", k + 1
        t = {"id": f"t{room['count']}", "token": None if ai else secrets.token_urlsafe(18), "name": name, "team": team,
             "color": color, "ai": bool(ai), "level": ai, "sub": False, "titles": 0, **self._blank()}
        room["teams"].append(t)
        return t

    # ── lobby ──
    def create(self, data, scope=None):
        with self.lock:
            self._cleanup()
            code = None
            while not code or code in self.games:
                code = "".join(self.rng.choice(CODE_CHARS) for _ in range(4))
            room = {"code": code, "v": 0, "status": "lobby", "admin": "t1", "scope": scope, "last": self.clock(), "teams": [],
                    "count": 0, "cfg": self._cfg(data, {}), "paused": False, "game": 1, "taken": [], "log": []}
            me = self._new_team(room, clean(data.get("name"), 20, "Capitán"), clean(data.get("team"), 24, "Mi Equipo"), data.get("color"))
            self.games[code] = room
            self._changed(room)
            return room, me

    @staticmethod
    def _cfg(data, old):
        return {"size": _int(data.get("size"), 2, 8, old.get("size", 4)),
                "mode": _one_of(data.get("mode"), ("open", "cards"), old.get("mode", "open")),
                "cup": _one_of(data.get("cup"), ("league", "cup"), old.get("cup", "league")),
                "secs": _int(data.get("secs"), 20, 300, old.get("secs", 60)),
                "level": _one_of(data.get("level"), E.LEVELS, old.get("level", "medium")),
                "speed": _one_of(data.get("speed"), SPEED, old.get("speed", "normal")),
                "stadium": _one_of(data.get("stadium"), STADIUMS, old.get("stadium", STADIUMS[0]))}

    def join(self, code, data, token=None):
        room = self.room(code)
        with self.lock:
            me = self.who(room, token)
            if me:
                return room, me
            if room["status"] != "lobby":
                raise GameError("started")
            if len(room["teams"]) >= 8:
                raise GameError("full")
            me = self._new_team(room, clean(data.get("name"), 20, "Jugador"), clean(data.get("team"), 24, "Equipo"), data.get("color"))
            room["cfg"]["size"] = max(room["cfg"]["size"], len(room["teams"]))
            self._changed(room)
            return room, me

    # ── every action from the screen ──
    def act(self, code, token, action, data):
        room = self.room(code)
        fn = getattr(self, "do_" + action, None) if re.fullmatch(r"[a-z]+", str(action)) else None
        if not fn:
            raise GameError("bad_action", 404)
        with self.lock:
            me = self.who(room, token)
            if not me:
                raise GameError("not_in_room", 403)
            self._tick(room, me)
            fn(room, me, data)
            if me not in room["teams"]:  # left the lobby
                self._changed(room)
                return {"left": True}
            self._tick(room, me)
            self._changed(room)
            return self.view(room, me)

    def look(self, code, token, v=None):
        room = self.room(code)
        with self.lock:
            me = self.who(room, token)
            if not me:  # someone with the link who has not joined: no names, only whether they can come in
                return {"code": room["code"], "status": room["status"], "guest": True,
                        "open": room["status"] == "lobby" and len(room["teams"]) < 8}
            self._tick(room, me)
            if v is not None and str(room["v"]) == str(v):
                return {"same": True, "v": room["v"], "now": self.clock(), "online": self._online(room)}
            return self.view(room, me)

    @staticmethod
    def _need(room, *status):
        if room["status"] not in status:
            raise GameError("wrong_moment")

    @staticmethod
    def _admin(room, me):
        if me["id"] != room["admin"]:
            raise GameError("only_admin", 403)

    def do_config(self, room, me, data):
        self._admin(room, me)
        self._need(room, "lobby")
        room["cfg"] = self._cfg(data, room["cfg"])
        room["cfg"]["size"] = max(room["cfg"]["size"], len(room["teams"]))

    def do_leave(self, room, me, data):
        if room["status"] != "lobby":
            return self._substitute(room, me)
        room["teams"].remove(me)
        if not room["teams"]:
            room["status"] = "closed"
            self.games.pop(room["code"], None)
        elif me["id"] == room["admin"]:
            room["admin"] = room["teams"][0]["id"]

    def do_kick(self, room, me, data):
        self._admin(room, me)
        t = self._team(room, data.get("id"))
        if not t or t is me or t["ai"]:
            raise GameError("bad_team")
        if room["status"] == "lobby":
            room["teams"].remove(t)
        else:
            self._substitute(room, t)

    def _substitute(self, room, t):
        """The computer plays for someone who left. They can take the team back at any time."""
        if t["ai"]:
            return
        t["ai"], t["sub"], t["level"] = True, True, room["cfg"]["level"]
        room["ai_at"] = self.clock() + self.pace
        if room["status"] == "setup":
            self._random_setup(room, t)
            self._all_set(room)
        if t["id"] == room["admin"]:
            other = next((x for x in room["teams"] if not x["ai"]), None)
            if other:
                room["admin"] = other["id"]

    def do_back(self, room, me, data):
        if me["sub"]:
            me["ai"], me["sub"], me["level"] = False, False, None
            if self._team(room, room["admin"])["ai"]:
                room["admin"] = me["id"]
            if room["status"] == "draft" and self._turn(room) is me:
                room["deadline"] = self.clock() + room["cfg"]["secs"]

    def do_start(self, room, me, data):
        self._admin(room, me)
        self._need(room, "lobby")
        names = [n for n in AI_TEAMS if n not in {t["team"] for t in room["teams"]}]
        self.rng.shuffle(names)
        while len(room["teams"]) < room["cfg"]["size"]:
            self._new_team(room, "IA", names.pop(), ai=room["cfg"]["level"])
        self._setup(room)

    # ── formation and coach ──
    def _setup(self, room):
        room.update(status="setup", taken=[], log=[], paused=False)
        for k in ("cup", "deadline", "order", "pick", "ai_at", "shown"):
            room.pop(k, None)
        for t in room["teams"]:
            t.update(self._blank())
        for t in room["teams"]:
            if t["ai"]:
                self._random_setup(room, t)

    def _random_setup(self, room, t):
        if not t["ready"]:
            busy = {x["coach"] for x in room["teams"]}
            t["formation"] = self.rng.choice(list(FORMATION_SLOTS))
            t["coach"] = self.rng.choice([c["name"] for c in COACHES if c["name"] not in busy])
            t["ready"] = True

    def _all_set(self, room):
        if all(t["ready"] for t in room["teams"]):
            self._draft(room)

    def do_setup(self, room, me, data):
        self._need(room, "setup")
        formation, coach = data.get("formation"), data.get("coach")
        if not isinstance(formation, str) or not isinstance(coach, str) or formation not in FORMATION_SLOTS or coach not in COACH_BY_NAME:
            raise GameError("bad_setup")
        if any(t is not me and t["coach"] == coach for t in room["teams"]):
            raise GameError("coach_taken")
        me["formation"], me["coach"], me["ready"] = formation, coach, True
        self._all_set(room)

    def do_force(self, room, me, data):
        """The admin doesn't want to wait: whoever hasn't chosen gets a formation and a coach at random."""
        self._admin(room, me)
        self._need(room, "setup")
        for t in room["teams"]:
            self._random_setup(room, t)
        self._all_set(room)

    # ── draft ──
    def _draft(self, room):
        order = [t["id"] for t in room["teams"]]
        self.rng.shuffle(order)
        room.update(status="draft", order=order, pick=0, taken=[], paused=False)
        self._clock_start(room)

    def _clock_start(self, room):
        now = self.clock()
        room["deadline"], room["ai_at"] = now + room["cfg"]["secs"], now + self.pace

    @staticmethod
    def _turn_id(room, pick=None):
        r, i = divmod(room["pick"] if pick is None else pick, len(room["order"]))
        return room["order"][i if r % 2 == 0 else -1 - i]  # snake: the last one of a round opens the next

    def _turn(self, room):
        return self._team(room, self._turn_id(room))

    def _my_turn(self, room, me):
        self._need(room, "draft")
        if room["paused"]:
            raise GameError("paused")
        if self._turn(room) is not me:
            raise GameError("not_turn")

    def _give(self, room, t, pid, slot, auto=False):
        t["squad"][slot] = pid
        room["taken"].append(pid)
        room["log"] = ([{"t": t["id"], "p": pid, "n": room["pick"] + 1, "auto": auto}] + room["log"])[:12]
        if sum(map(bool, t["squad"])) <= room["pick"] // len(room["order"]):  # let someone go: still owes a player, same clock
            room["ai_at"] = self.clock() + self.pace
            return
        room["pick"] += 1
        if room["pick"] < 11 * len(room["order"]):
            return self._clock_start(room)
        room["status"], room["deadline"] = "review", self.clock() + REVIEW_SECS
        for x in room["teams"]:
            x["ready"], x["offers"] = False, {}

    def _cards(self, room, t, slot):
        """The five cards of a slot. They stay the same until they are used, so nobody can shuffle by reopening."""
        key, taken = str(slot), set(room["taken"])
        have = [p for p in t["offers"].get(key, []) if p not in taken]
        if len(have) < 5:
            have += E.deal(FORMATION_SLOTS[t["formation"]][slot], taken | set(have), self.rng, 5 - len(have))
        t["offers"][key] = sorted(have, key=lambda p: -BY_ID[p]["ovr"])
        return t["offers"][key]

    def _computer_pick(self, room, t, level, auto=False):
        pool = None
        if room["cfg"]["mode"] == "cards":
            pool = {i: self._cards(room, t, i) for i in range(11) if not t["squad"][i]}
        pid, slot = E.choose(t["squad"], t["formation"], set(room["taken"]), level, self.rng, pool)
        self._give(room, t, pid, slot, auto)

    @staticmethod
    def _slot(data, key="slot"):
        n = data.get(key)
        if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= 10:
            raise GameError("bad_slot")
        return n

    @staticmethod
    def _free_player(room, data):
        pid = data.get("player")
        if not isinstance(pid, str) or pid not in BY_ID:
            raise GameError("no_player", 404)
        if pid in room["taken"]:
            raise GameError("taken")
        return pid

    def do_offer(self, room, me, data):
        self._need(room, "draft", "review")
        if room["cfg"]["mode"] != "cards":
            raise GameError("bad_action")
        slot = self._slot(data)
        if room["status"] == "draft":
            self._my_turn(room, me)
            if me["squad"][slot]:
                raise GameError("slot_full")
        self._cards(room, me, slot)

    def do_pick(self, room, me, data):
        self._my_turn(room, me)
        pid = self._free_player(room, data)
        cards = room["cfg"]["mode"] == "cards"
        if data.get("slot") is None and not cards:
            slot = E.best_slot(BY_ID[pid], me["squad"], FORMATION_SLOTS[me["formation"]])
        else:
            slot = self._slot(data)
        if me["squad"][slot]:
            raise GameError("slot_full")
        if cards and pid not in me["offers"].get(str(slot), []):
            raise GameError("not_offered")
        self._give(room, me, pid, slot)

    def do_drop(self, room, me, data):
        """Let a player go: he is back on the list at once and anyone may take him. The team fills the place in its
        next turn (or in this one), which doesn't end until it has all the players it should have by then."""
        self._need(room, "draft")
        if room["paused"]:
            raise GameError("paused")
        if me["id"] not in (self._turn_id(room, n) for n in range(room["pick"], 11 * len(room["order"]))):
            raise GameError("no_turns")
        slot, left = self._slot(data), me.get("drops", DROPS)
        if not me["squad"][slot]:
            raise GameError("bad_slot")
        if left < 1:
            raise GameError("no_drops")
        room["taken"].remove(me["squad"][slot])
        me["squad"][slot], me["drops"] = None, left - 1

    def do_auto(self, room, me, data):
        self._my_turn(room, me)
        self._computer_pick(room, me, "medium", True)

    def do_move(self, room, me, data):
        self._need(room, "draft", "review")
        a, b = self._slot(data, "from"), self._slot(data, "to")
        s = me["squad"]
        s[a], s[b] = s[b], s[a]
        me["offers"] = {}  # the cards belong to a position: they are dealt again when places change

    def do_arrange(self, room, me, data):
        self._need(room, "review")
        me["squad"] = E.arrange(me["squad"], me["formation"], me["coach"])

    def do_pause(self, room, me, data):
        self._admin(room, me)
        self._need(room, "draft", "review")
        now = self.clock()
        if room["paused"]:
            room["paused"] = False
            room["deadline"], room["ai_at"] = now + room.pop("left", 30), now + self.pace
        else:
            room["paused"], room["left"] = True, max(5, room["deadline"] - now)

    # ── last changes ──
    def do_swap(self, room, me, data):
        self._need(room, "review")
        slot = self._slot(data)
        if me["swaps"] < 1:
            raise GameError("no_swaps")
        pid = self._free_player(room, data)
        if room["cfg"]["mode"] == "cards" and pid not in me["offers"].get(str(slot), []):
            raise GameError("not_offered")
        room["taken"].remove(me["squad"][slot])
        room["taken"].append(pid)
        me["squad"][slot] = pid
        me["swaps"] -= 1

    def do_ready(self, room, me, data):
        self._need(room, "review")
        me["mentality"] = _one_of(data.get("mentality"), E.MENTALITY, me["mentality"])
        me["ready"] = True

    def do_unready(self, room, me, data):
        self._need(room, "review")
        me["ready"] = False

    # ── matches ──
    def _kickoff(self, room):
        level = {}
        for t in room["teams"]:
            if t["ai"] and t["level"] in ("hard", "legend"):
                t["squad"] = E.arrange(t["squad"], t["formation"], t["coach"])
            p = E.power(t["squad"], t["formation"], t["coach"])
            level[t["id"]] = p["att"] + p["mid"] + p["def"]
        mean = sum(level.values()) / len(level)
        for t in room["teams"]:
            if t["ai"] and not t["sub"]:
                t["mentality"] = "def" if level[t["id"]] < mean - 5 else "att" if level[t["id"]] > mean + 5 else "bal"
        cup = E.tournament(room["teams"], room["cfg"]["cup"], self.rng)
        at, one = self.clock() + 5, SPEED[room["cfg"]["speed"]]
        for r in cup["rounds"]:
            r["start"], longest = at, one
            for m in r["matches"]:
                m["secs"] = round(one * (4 / 3 if m["et"] else 1), 1)
                longest = max(longest, m["secs"] + (len(m["pens"]["kicks"]) * 1.6 + 1 if m["pens"] else 0))
            r["end"] = round(at + longest, 1)
            at = r["end"] + BREAK
        room.update(status="matches", cup=cup, shown=0, paused=False)

    def do_skip(self, room, me, data):
        """The admin jumps to the end of the round on screen, or to the next kick-off during the break."""
        self._admin(room, me)
        self._need(room, "matches")
        now, rounds = self.clock(), room["cup"]["rounds"]
        left = [r for r in rounds if r["end"] > now]
        if left:
            jump = (left[0]["start"] if left[0]["start"] > now else left[0]["end"]) - now
            for r in left:
                r["start"] -= jump
                r["end"] -= jump

    def do_rematch(self, room, me, data):
        self._admin(room, me)
        self._need(room, "done")
        room["game"] += 1
        self._setup(room)

    # ── the clock ──
    def _online(self, room):
        now = self.clock()
        return [t["id"] for t in room["teams"] if now - self.seen.get((room["code"], t["id"]), 0) < 12]

    def _tick(self, room, me):
        now = self.clock()
        gap, room["last"] = now - room["last"], now
        self.seen[(room["code"], me["id"])] = now
        if len(self.seen) > 5000:
            self.seen = {k: v for k, v in self.seen.items() if now - v < 600}
        if gap > AWAY and room["status"] in ("draft", "review") and not room["paused"]:
            room["deadline"] += gap
            room["ai_at"] = now + self.pace
        # An admin who disappeared can't hold everyone else up
        if me["id"] != room["admin"] and not me["ai"]:
            boss = (room["code"], room["admin"])
            if gap > AWAY:
                self.seen[boss] = now
            elif now - self.seen.setdefault(boss, now) > 90:
                room["admin"] = me["id"]
                self._changed(room)
        before = room["status"], room.get("pick"), room.get("shown")
        while room["status"] == "draft" and not room["paused"]:
            t = self._turn(room)
            if t["ai"] and now >= room["ai_at"]:
                self._computer_pick(room, t, t["level"])
            elif not t["ai"] and now >= room["deadline"]:
                self._computer_pick(room, t, "medium", True)
            else:
                break
        if room["status"] == "review" and not room["paused"]:
            if now >= room["deadline"] or all(t["ready"] or t["ai"] for t in room["teams"]):
                self._kickoff(room)
        if room["status"] == "matches":
            rounds = room["cup"]["rounds"]
            room["shown"] = sum(1 for r in rounds if r["start"] - BREAK + 1 <= now)
            if now >= rounds[-1]["end"]:
                room["status"], room["shown"] = "done", len(rounds)
                self._team(room, room["cup"]["champion"])["titles"] += 1
                if self.finished:
                    self.finished(room)
        if (room["status"], room.get("pick"), room.get("shown")) != before:
            self._changed(room)

    # ── what each person sees ──
    def view(self, room, me):
        st = room["status"]
        out = {k: room.get(k) for k in ("code", "v", "status", "admin", "cfg", "paused", "game", "taken", "log")}
        out.update(now=self.clock(), me=me["id"], online=self._online(room), swaps=me["swaps"], drops=me.get("drops", DROPS), teams=[])
        for t in room["teams"]:
            pub = {k: t[k] for k in ("id", "name", "team", "color", "ai", "level", "sub", "titles", "formation", "coach", "ready", "squad")}
            if t is me or st in ("matches", "done"):  # tactics are a secret until kick-off
                pub["mentality"] = t["mentality"]
            if t["formation"]:
                pub["power"] = E.power(t["squad"], t["formation"], t["coach"])
            out["teams"].append(pub)
        if st == "draft":
            total = 11 * len(room["order"])
            out.update(turn=self._turn_id(room), pick=room["pick"], total=total,
                       next=[self._turn_id(room, n) for n in range(room["pick"], min(room["pick"] + 8, total))])
        if st in ("draft", "review"):
            out.update(deadline=room["deadline"], left=room.get("left"))
            if room["cfg"]["mode"] == "cards":
                out["offers"] = {k: [p for p in v if p not in room["taken"]] for k, v in me["offers"].items()}
        if st in ("matches", "done"):
            cup = room["cup"]
            out["cup"] = {"mode": cup["mode"], "rounds": cup["rounds"][:room["shown"]]}
            if st == "done":
                out["cup"].update({k: cup[k] for k in ("champion", "table", "scorers", "mvp")})
        return out


def summary(room):
    """The line that stays in the family's history when a game ends."""
    cup, names = room["cup"], {t["id"]: t for t in room["teams"]}
    champ = names[cup["champion"]]
    last = cup["rounds"][-1]["matches"][-1]
    top = cup["scorers"][0] if cup["scorers"] else None
    return {"room_code": room["code"], "game": room["game"], "mode": room["cfg"]["mode"], "format": cup["mode"],
            "champion_name": champ["name"], "champion_team": champ["team"], "champion_ai": bool(champ["ai"] and not champ["sub"]),
            "teams": [{"name": t["name"], "team": t["team"], "color": t["color"], "ai": bool(t["ai"] and not t["sub"])} for t in room["teams"]],
            "details": {"champion_color": champ["color"], "formation": champ["formation"], "coach": champ["coach"], "squad": champ["squad"],
                        "last": {"a": names[last["a"]]["team"], "b": names[last["b"]]["team"], "score": last["score"],
                                 "pens": last["pens"]["score"] if last["pens"] else None},
                        "top": {"player": top["p"], "goals": top["g"], "team": names[top["t"]]["team"]} if top else None,
                        "mvp": {"player": cup["mvp"]["p"], "team": names[cup["mvp"]["t"]]["team"]}}}

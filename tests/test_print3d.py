"""3D Print hub: the owner's personal hub. Only the owner gets in; files go to private Storage; the clicker
generator makes valid STL files.  Run:  python tests/test_print3d.py"""
from harness import *  # noqa: F401,F403

import io
import struct
import app as A

seed()
DB["print3d_projects"], DB["print3d_files"] = [], []
OWNER = "owner@example.com"

# ── who gets in ──
check("page: owner yes", get("/print3d", OWNER).status_code == 200)
check("page: a Manager is sent home", get("/print3d", "Hana").status_code == 302)
check("API: Manager refused", get("/api/print3d/projects", "Hana").status_code == 403)
check("API: anonymous refused", client().get("/api/print3d/projects").status_code == 401)
check("home tile and side bar entry only for the owner",
      "print3d" in get("/api/me/hubs", OWNER).json["preview"] and "print3d" not in (get("/api/me/hubs", "Hana").json.get("preview") or [])
      and any(i["key"] == "print3d" for i in get("/api/me/admin-rail", OWNER).json["items"]))

# ── projects ──
r = send("POST", "/api/print3d/projects", OWNER, {"name": "Clicker for Tiago"})
pid = r.json["project"]["id"]
check("create a project", r.json["ok"] and get("/api/print3d/projects", OWNER).json["projects"][0]["name"] == "Clicker for Tiago")
check("a project needs a name", send("POST", "/api/print3d/projects", OWNER, {"name": " "}).status_code == 400)
r = send("PATCH", f"/api/print3d/projects/{pid}", OWNER, {"notes": "PLA, 0.2", "fit": {"hole": 14.2, "cross_w": 9}})
check("save notes and the fit (values kept in range)", r.json["ok"] and r.json["project"]["fit"] == {"hole": 14.2, "cross_w": 1.5})
check("a Manager can't change it", send("PATCH", f"/api/print3d/projects/{pid}", "Hana", {"name": "x"}).status_code == 403)

# ── files ──
cl = as_user(OWNER)
png = b"\x89PNG\r\n\x1a\n" + b"0" * 100
r = cl.post(f"/api/print3d/projects/{pid}/files", data={"files": [(io.BytesIO(png), "photo of switch.png"),
                                                               (io.BytesIO(b"solid x\nendsolid x\n"), "part.stl"),
                                                               (io.BytesIO(b"MZ..."), "virus.exe")]},
            content_type="multipart/form-data")
check("upload photos and models; other types refused", r.json["ok"] and len(r.json["files"]) == 2 and len(r.json["errors"]) == 1)
check("files go to the private print3d bucket", sum(1 for k in STORAGE if k.startswith("print3d/" + pid)) == 2)
files = get(f"/api/print3d/projects/{pid}/files", OWNER).json["files"]
photo = next(f for f in files if f["kind"] == "photo")
model = next(f for f in files if f["kind"] == "model")
check("a photo opens in the page", get(f"/api/print3d/files/{photo['id']}", OWNER).headers["Content-Disposition"] == "inline")
d = get(f"/api/print3d/files/{model['id']}", OWNER)
check("a model downloads with its name", d.status_code == 200 and "attachment" in d.headers["Content-Disposition"] and d.data.startswith(b"solid"))
check("nobody else can read a file", get(f"/api/print3d/files/{model['id']}", "Hana").status_code == 403)
check("odd ids are refused", get("/api/print3d/files/..%2F..%2Fsecret", OWNER).status_code == 404)


# ── generator ──
def stl_ok(blob):
    n = struct.unpack("<I", blob[80:84])[0]
    return n > 100 and len(blob) == 84 + 50 * n


for part in ("fit_test", "body", "keycap"):
    r = send("POST", "/api/print3d/generate/clicker", OWNER, {"part": part, "keys": 3, "hole": 14.1, "cross_w": 1.3})
    check(f"generator makes a valid STL: {part}", r.status_code == 200 and stl_ok(r.data))
r = send("POST", "/api/print3d/generate/clicker", OWNER, {"part": "body", "keys": 99, "hole": 2, "project_id": pid})
check("generator keeps sizes in range and saves into the project",
      r.json["ok"] and r.json["file"]["source"] == "generated" and "6keys_hole13.8" in r.json["file"]["filename"])
check("generator refused to others", send("POST", "/api/print3d/generate/clicker", "Hana", {"part": "body"}).status_code == 403)
check("audited", any(a.get("action") == "print3d.file_upload" for a in DB["audit_log"]))

done("print3d")

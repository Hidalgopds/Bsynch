"""ERP step 2 (each company sees only its own ERP data) and ERP consultants (one person working inside
several client companies' ERP). Run:  python tests/test_erp_consultant.py"""
from harness import *  # noqa: F401,F403

import app as A

seed()
DB["app_users"].append({"id": "u-con", "name": "Connie", "username": "connie", "email": "connie@example.com", "role": "worker",
                        "approved": True, "password": bcrypt.hashpw(b"pw-connie", bcrypt.gensalt(4)).decode(),
                        "totp_enabled": False, "contractor_company": None})
DB["contractor_companies"] = [
    {"slug": "tdg", "name": "TDG Energy Services", "status": "active", "hubs": ["erp"], "billing_exempt": True},
    {"slug": "acme", "name": "Acme Field Co", "status": "active", "hubs": ["erp"]},
    {"slug": "beta", "name": "Beta Builders", "status": "active", "hubs": ["erp"]},
    {"slug": "hicons", "name": "Hicons", "status": "active", "hubs": ["contractor"]}]
A.CONTRACTOR_COMPANIES.reload()
A.ERP_COMPANIES.reload()
A.CRON_SECRET = "test-cron-key"
OWN = "owner@example.com"
DB["contacts"] = [{"id": "k-tdg", "name": "TDG Inspector", "company": "tdg"}]
# ERP crews are accounts: TDG's have no company (as before), other companies' carry their slug
DB["app_users"] += [{"id": "u-tw", "name": "TDG Welder", "role": "lead", "approved": True, "pin": None, "password": None},
                    {"id": "u-af", "name": "Acme Fitter", "role": "lead", "approved": True, "pin": None, "password": None,
                     "contractor_company": "acme"}]

check("ERP is separated by company", A.ERP_SEPARATED is True)

# ── the owner names the consultant and the companies they hold ──
check("only the owner assigns consultants",
      send("POST", "/api/platform/erp-consultants", "Hana", {"name": "Connie", "companies": ["acme"]}).status_code == 403)
r = send("POST", "/api/platform/erp-consultants", OWN, {"name": "Connie", "companies": ["acme", "beta", "nope"]})
check("owner assigns Acme and Beta (unknown ids dropped)", r.json["ok"] and r.json["consultants"]["Connie"] == ["acme", "beta"])
check("assignment is audited", any(a["action"] == "erp.consultant_set" and a["target"] == "Connie" for a in DB["audit_log"]))

# two-step verification is required before a consultant can work
con = as_user("connie")
check("without two-step she only reaches her account page", con.get("/api/contacts").status_code == 403
      and con.get("/erp-hub").headers.get("Location", "").endswith("/contractor/account"))
check("her account page opens", con.get("/contractor/account").status_code == 200)
next(u for u in DB["app_users"] if u["name"] == "Connie")["totp_enabled"] = True
check("consultant's home shows ERP and Settings only", con.get("/api/me/hubs").json["tiles"] == ["erp", "settings"])
check("consultant sees the ERP Home", con.get("/erp-hub").status_code == 200)
lst = {c["slug"] for c in con.get("/api/erp-hub").json["companies"]}
check("ERP Home lists only her companies (no TDG)", lst == {"acme", "beta"})
check("she can't open TDG", con.get("/erp-hub/tdg").headers["Location"].endswith("/erp-hub"))
check("she opens Acme", con.get("/erp-hub/acme").headers["Location"].endswith("/erp"))

# ── inside Acme she sees and writes only Acme ──
check("contacts: TDG's are hidden from Acme", con.get("/api/contacts").json == [])
check("she adds a contact (the firm stays as its organization)",
      con.post("/api/contacts", json={"name": "Acme Buyer", "company": "Some Supplier", "phone": "555-0101"}).json["ok"])
new = next(c for c in DB["contacts"] if c["name"] == "Acme Buyer")
check("new row belongs to Acme, set by the server", new["company"] == "acme" and new["organization"] == "Some Supplier")
check("the screen still gets the firm as 'company'", con.get("/api/contacts").json[0]["company"] == "Some Supplier")
con.patch("/api/contacts/k-tdg", json={"name": "hacked"})
check("she can't edit a TDG row by id", next(c for c in DB["contacts"] if c["id"] == "k-tdg")["name"] == "TDG Inspector")
con.patch("/api/contacts/" + new["id"], json={"name": "Acme Buyer 2", "company": "tdg"})
check("a row never moves to another company", new["company"] == "acme" and new["name"] == "Acme Buyer 2")
w = con.get("/api/workers")
check("workers: she sees Acme's crew, not TDG's", b"Acme Fitter" in w.data and b"TDG Welder" not in w.data)
check("ERP admin powers inside her company", con.get("/api/notifications/admin").status_code != 403)

# ── the owner, in TDG, doesn't see Acme ──
own = as_user(OWN)
own.get("/erp-hub/tdg")
names = [c["name"] for c in own.get("/api/contacts").json]
check("owner in TDG sees TDG only", names == ["TDG Inspector"])
tdg_people = own.get("/api/users").data
check("TDG keeps its crews with old firm names, not Acme's", b"TDG Welder" in tdg_people and b"Acme Fitter" not in tdg_people)
own.get("/erp-hub/acme")
check("owner can open any company", [c["name"] for c in own.get("/api/contacts").json] == ["Acme Buyer 2"])

# ── everything outside the ERP is closed to her ──
check("no Platform Admin", con.get("/api/platform/erp-consultants").status_code == 403)
u = con.get("/api/users")
check("people list is Acme's only", b"Acme Fitter" in u.data and b"TDG Welder" not in u.data and b"Hana" not in u.data)
check("she adds a crew member to Acme", con.post("/api/users", json={"name": "Acme Helper", "role": "worker"}).json["ok"]
      and next(x for x in DB["app_users"] if x["name"] == "Acme Helper")["contractor_company"] == "acme")
con.delete("/api/users/by-name/TDG Welder", json={})
check("she can't remove a TDG person", any(x["name"] == "TDG Welder" for x in DB["app_users"]))
check("no global ERP settings change", con.post("/api/config/role_permissions", json={"value": {}}).status_code == 403)
check("no Contractor", con.get("/contractor-hub").status_code == 302)
check("no Home Lab", con.get("/api/homelab/kids").status_code == 403)

# ── she registers a new company: it waits for the owner ──
r = con.post("/api/erp-hub/companies", json={"name": "Gamma Services"})
check("consultant registers a company, pending", r.json["ok"] and r.json["status"] == "pending" and r.json["slug"] == "gamma-services")
row = next(c for c in DB["contractor_companies"] if c["slug"] == "gamma-services")
check("pending, ERP only, never a demo", row["status"] == "pending" and row["hubs"] == ["erp"] and row["is_demo"] is False)
check("it is assigned to her", "gamma-services" in send("GET", "/api/platform/erp-consultants", OWN).json["consultants"]["Connie"])
gam = next(c for c in con.get("/api/erp-hub").json["companies"] if c["slug"] == "gamma-services")
check("she sees it as not ready", gam["status"] == "pending" and not gam["ready"])
check("she can't open it before approval", con.get("/erp-hub/gamma-services").headers["Location"].endswith("/erp-hub"))
check("owner sees it to review", any(s["slug"] == "gamma-services" for s in send("GET", "/api/platform/signups", OWN).json["signups"]))
check("owner approves", send("POST", "/api/platform/signups/gamma-services/approve", OWN).json["ok"])
A.ERP_COMPANIES.reload()
check("after approval she opens it", con.get("/erp-hub/gamma-services").headers["Location"].endswith("/erp"))
check("a taken id is refused", con.post("/api/erp-hub/companies", json={"name": "Acme"}).status_code in (400, 409)
      or con.post("/api/erp-hub/companies", json={"name": "x", "slug": "acme"}).status_code == 409)
check("people without the role can't register ERP companies",
      send("POST", "/api/erp-hub/companies", "Hana", {"name": "Delta"}).status_code == 403)

# ── a client company that works with a consultant reaches its ERP ──
DB["app_users"].append({"id": "u-acme", "name": "Ana Acme", "username": "ana", "email": "ana@example.com", "role": "admin",
                        "approved": True, "password": bcrypt.hashpw(b"pw-ana", bcrypt.gensalt(4)).decode(),
                        "totp_enabled": False, "contractor_company": "acme"})
ana = as_user("ana")
check("Acme's own people see the ERP tile", "erp" in ana.get("/api/me/hubs").json["tiles"])
check("Acme's people reach Acme's ERP only", b"Acme Fitter" in ana.get("/api/workers").data
      and b"TDG Welder" not in ana.get("/api/workers").data)

# ── the daily job runs once per company ──
DB["checkins"] = [{"id": "c1", "worker_name": "TDG Welder", "date": A.date.today().isoformat(), "checked_out_at": None, "company": "tdg"},
                  {"id": "c2", "worker_name": "Acme Fitter", "date": A.date.today().isoformat(), "checked_out_at": None, "company": "acme"}]
DB["attendance_reports"] = []
r = client().post("/api/auto-checkout?key=test-cron-key")
check("daily job closes every company's open check-ins", r.status_code == 200 and r.json["auto_checked_out"] == 2
      and all(c["checked_out_at"] for c in DB["checkins"]))
absent = {(a["worker_name"], a["company"]) for a in DB["attendance_reports"]}
check("absences are written in each worker's own company", ("TDG Welder", "tdg") not in absent and ("Acme Fitter", "acme") not in absent)

# ── the owner invites a new consultant by email ──
MAIL.clear()
r = send("POST", "/api/platform/erp-consultants", OWN, {"name": "Nora New", "email": "nora@example.com", "companies": ["beta"]})
nora = next((u for u in DB["app_users"] if u["name"] == "Nora New"), None)
check("new consultant: account created and invited", r.json["ok"] and r.json["invited"] and nora and nora["contractor_company"] is None
      and any("nora@example.com" in m["to"] for m in MAIL))
check("invite audited", any(a["action"] == "erp.consultant_invited" for a in DB["audit_log"]))
check("a used email is refused", send("POST", "/api/platform/erp-consultants", OWN,
      {"name": "Other", "email": "nora@example.com", "companies": []}).status_code == 409)

# ── removing the consultant closes the door ──
send("POST", "/api/platform/erp-consultants", OWN, {"name": "Connie", "remove": True})
next(u for u in DB["app_users"] if u["name"] == "Connie")["totp_enabled"] = False
forget_sessions()
check("removed consultant no longer sees the ERP Home list", as_user("connie").get("/api/erp-hub").status_code == 403)

done("erp_consultant")

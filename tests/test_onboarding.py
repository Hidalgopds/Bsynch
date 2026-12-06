"""Guided start: a new company's Manager sees first steps that tick themselves from real data; nobody else
sees them, and they can be hidden for good.  Run:  python tests/test_onboarding.py"""
from harness import *  # noqa: F401,F403

import app as A

seed()
A.SAAS_INSTANT_TRIAL = True
DB["contractor_companies"] = [{"slug": "hicons", "name": "Hicons", "status": "active", "billing_exempt": True, "billing_status": "none"},
                              {"slug": "bsynch", "name": "Bsynch", "status": "active", "billing_exempt": True, "billing_status": "none"}]
A.CONTRACTOR_COMPANIES.reload()
cl = client()
r = cl.post("/api/public/signup", json={"company": "Fix It Fast", "name": "Nina Test", "email": "nina@example.com",
                                        "password": "longpass1", "consent": True, "lang": "en"})
co = "fix-it-fast"
check("new company created", r.json.get("ok") and co in A.CONTRACTOR_COMPANIES)

d = cl.get(f"/api/contractor/{co}/onboarding").json
check("new company's Manager sees the first steps", d["show"] and d["total"] == 6 and d["done"] == 0
      and [s["key"] for s in d["steps"]] == ["profile", "client", "estimate", "job", "invoice", "team"])
check("trial days shown", d["trial_days_left"] in (13, 14))
check("each step links inside its own company", all(co in s["href"] for s in d["steps"]))

# steps tick themselves from real data
DB.setdefault("contractor_contacts", []).append({"id": "c1", "company": co, "kind": "client", "name": "A Client"})
DB.setdefault("contractor_estimates", []).append({"id": "e1", "company": co})
d = cl.get(f"/api/contractor/{co}/onboarding").json
ticked = {s["key"] for s in d["steps"] if s["done"]}
check("client and estimate tick themselves", ticked == {"client", "estimate"} and d["done"] == 2)
DB.setdefault("contractor_contacts", []).append({"id": "c2", "company": "hicons", "kind": "client", "name": "Not mine"})
check("another company's data never counts", cl.get(f"/api/contractor/{co}/onboarding").json["done"] == 2)

# who sees it
check("Hicons' Manager: no first steps", get("/api/contractor/hicons/onboarding", "Hana").json["show"] is False)
check("someone from another company: nothing", get(f"/api/contractor/{co}/onboarding", "Hana").json["show"] is False)
check("anonymous: refused", client().get(f"/api/contractor/{co}/onboarding").status_code == 401)
check("Contractor screens load the card script", "onboarding.js" in open("static/contractor-scope.js").read())

# hide for good
check("someone else can't hide it", send("POST", f"/api/contractor/{co}/onboarding", "Hana", {"hide": True}).json["show"] is False
      and cl.get(f"/api/contractor/{co}/onboarding").json["show"] is True)
cl.post(f"/api/contractor/{co}/onboarding", json={"hide": True})
check("the Manager hides it for good", cl.get(f"/api/contractor/{co}/onboarding").json["show"] is False)
check("hiding is audited", any(a.get("action") == "company.onboarding_hidden" for a in DB["audit_log"]))

done("onboarding")

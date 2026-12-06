"""Sign-up with the instant free trial (owner's decision, 2026-12-06): the company is active right away,
the person is signed in, and they only see their own company.  Run:  python tests/test_signup_instant.py"""
from harness import *  # noqa: F401,F403

import app as A

seed()
DB["contractor_companies"] = [{"slug": "hicons", "name": "Hicons", "status": "active", "billing_exempt": True, "billing_status": "none"},
                              {"slug": "bsynch", "name": "Bsynch", "status": "active", "billing_exempt": True, "billing_status": "none"}]
A.CONTRACTOR_COMPANIES.reload()
A.SAAS_INSTANT_TRIAL = True
A._PUBLIC_FORMS[:] = [(p, b, 1000 if b == "f-signup" else lim, w) for p, b, lim, w in list(A._PUBLIC_FORMS)]

page = client().get("/signup?lang=es").data
check("sign-up page says the trial starts today", b"INSTANT = true" in page)
check("price on the page is $49", b"$49" in page)

GOOD = {"company": "Handy Pro LLC", "name": "Tess Test", "email": "tess@example.com", "password": "longpass1",
        "consent": True, "hubs": ["contractor"], "lang": "es"}
cl = client()
MAIL.clear()
r = cl.post("/api/public/signup", json=GOOD)
row = next((c for c in DB["contractor_companies"] if c["slug"] == "handy-pro"), {})
user = next((u for u in DB["app_users"] if u.get("email") == "tess@example.com"), {})
check("sign-up ok and active right away", r.status_code == 200 and r.json["ok"] and r.json["active"] and r.json["next"] == "/contractor-hub")
check("company active on a 14-day trial", row.get("status") == "active" and row.get("billing_status") == "trial"
      and row.get("trial_ends_at") and row.get("approved_by") == "self-signup")
check("account approved, password hashed", user.get("approved") is True and str(user.get("password", "")).startswith("$2"))
check("signer is the company's Manager", A._ct_company_roles("handy-pro").get("Tess Test") == "admin")
check("signed in already: sees their company", "handy-pro" in (cl.get("/api/contractor/me").json.get("access") or {}))
check("only their own company", set((cl.get("/api/contractor/me").json.get("access") or {})) == {"handy-pro"})
check("client tiles only (Contractor + Settings)", cl.get("/api/me/hubs").json["tiles"] == ["contractor", "settings"])
check("can't open Hicons' work orders", cl.get("/api/contractor/hicons/jobs").status_code in (401, 403, 404))
check("welcome email to the person, notice to the owner",
      any("tess@example.com" in m["to"] and "lista" in m["subject"] for m in MAIL)
      and any("free trial" in m["subject"] for m in MAIL))
check("no signed agreement on the free trial", cl.get("/api/contractor/agreement").json["signed"] is True)
check("audited", any(a.get("action") == "saas.signup" and (a.get("detail") or {}).get("instant") for a in DB["audit_log"]))
check("same email twice refused", client().post("/api/public/signup", json={**GOOD, "company": "Other"}).status_code == 409)
check("honeypot still stops bots", client().post("/api/public/signup", json={**GOOD, "email": "bot@example.com", "website": "x"}).json["ok"]
      and not any(u.get("email") == "bot@example.com" for u in DB["app_users"]))

done("signup_instant")

"""Marketing: public sales landing in English and Spanish.
Run:  python tests/test_marketing.py"""
import re

from harness import *  # noqa: F401,F403

seed()
anon = client()

# ── public, no login needed ──
r = anon.get("/marketing")
check("landing is public", r.status_code == 200 and r.mimetype == "text/html")
html = r.get_data(as_text=True)
check("defaults to English", '<html lang="en">' in html and "Request a demo" in html)

# ── language: ?lang= wins, then the browser ──
es = anon.get("/marketing?lang=es").get_data(as_text=True)
check("Spanish with ?lang=es", '<html lang="es">' in es and "Pide una demostración" in es)
br = anon.get("/marketing", headers={"Accept-Language": "es-MX,es;q=0.9"}).get_data(as_text=True)
check("Spanish from the browser language", '<html lang="es">' in br)
bad = anon.get("/marketing?lang=xx", headers={"Accept-Language": "fr"}).get_data(as_text=True)
check("unknown language falls back to English", '<html lang="en">' in bad)
check("cache varies by language", "Accept-Language" in anon.get("/marketing").headers.get("Vary", ""))

# ── the switcher and the ways in ──
check("both languages linked", 'href="/marketing?lang=en"' in html and 'href="/marketing?lang=es"' in html)
check("sign-in link", 'href="/login"' in html)
check("terms and privacy linked", 'href="/terms"' in html and 'href="/privacy"' in html)
check("demo link still goes to the form", 'href="#demo"' in html and 'id="leadForm"' in html)
check("form has the hidden trap field", 'name="website"' in html)

# ── main button: start the free trial at /signup, in the same language ──
check("main button 'Start free' goes to /signup (EN)",
      'href="/signup?lang=en" data-cta="signup-hero">Start free<' in html)
check("main button 'Empieza gratis' goes to /signup (ES)",
      'href="/signup?lang=es" data-cta="signup-hero">Empieza gratis<' in es)
check("pricing and closing buttons go to /signup too",
      'data-cta="signup-pricing"' in html and 'data-cta="signup-final"' in html and 'data-cta="demo-hero"' not in html)
check("no demo needed before the trial", "after your demo" not in html and "después de tu demostración" not in es)

# ── price (owner, 2026-12-06): $49/month, 5 people included, $8 each extra, 14 days free, no card ──
check("EN price: $49, 5 people, $8 extra", "$49" in html and "5 people included" in html and "$8/month for each extra person" in html)
check("EN trial: 14 days, no card, starts at sign-up",
      "14 days free, no credit card. Starts the moment you sign up." in html)
check("ES price: $49, 5 personas, $8 extra", "$49" in es and "5 personas incluidas" in es and "$8/mes por cada persona extra" in es)
check("ES trial: 14 días, sin tarjeta, al registrarse",
      "14 días gratis, sin tarjeta. Empieza al momento de registrarte." in es)
check("no other prices (old $149 gone)", set(re.findall(r"\$\d+", html)) == {"$49", "$8"}
      and set(re.findall(r"\$\d+", es)) == {"$49", "$8"})

# the page reads the same settings as /signup and billing: change them and the page follows
import app as A  # noqa: E402
_old = (A.SAAS_BASE_USD, A.SAAS_SEAT_USD, A.SAAS_INCLUDED_SEATS)
A.SAAS_BASE_USD, A.SAAS_SEAT_USD, A.SAAS_INCLUDED_SEATS = 149.0, 10.0, 8
moved = anon.get("/marketing?lang=en").get_data(as_text=True)
A.SAAS_BASE_USD, A.SAAS_SEAT_USD, A.SAAS_INCLUDED_SEATS = _old
check("price follows the Render settings", "$149" in moved and "8 people included" in moved and "$10/month" in moved
      and "$49" not in moved)

# ── message for trades and home services (Settings request 2026-11-25), same as /signup ──
check("EN headline for trades", "Quote, schedule and get paid from your phone." in html and "handyman" in html.lower())
check("ES headline for trades", "Cotiza, agenda y cobra tus trabajos desde el teléfono." in es and "handyman" in es.lower())
check("old construction message gone", "contracting business" not in html and "empresa de construcción" not in es)
_flow = ["Quotes they accept online", "Your schedule", "Techs on the job", "Invoices that get paid"]
check("features follow the trade owner's flow: quote → schedule → tech → invoice",
      all(x in html for x in _flow) and [html.index(x) for x in _flow] == sorted(html.index(x) for x in _flow))
# ERP is not sold yet (SAAS_HUBS_READY): it may only appear under "Coming soon", never as a feature you get today
_cards = html.split('class="grid"')[1].split('class="big"')[0]
check("ERP features not promised as included", "PIN" not in _cards and "Timesheets" not in _cards and "Inventory" not in _cards)
check("ERP shown as coming soon for larger crews (EN/ES)", "For larger crews" in html and "Coming soon" in html
      and "Para cuadrillas grandes" in es and "Próximamente" in es)
check("ERP is really not on sale yet", "erp" not in A.SAAS_HUBS_READY)

# ── bsynch.com opens the landing for visitors, with the new price ──
home = anon.get("/?lang=en")
hb = home.get_data(as_text=True)
check("bsynch.com shows the landing to visitors", home.status_code == 200 and "Start free" in hb and "$49" in hb and "$149" not in hb)

# ── nothing sensitive in a public page ──
low = html.lower()
check("no Supabase details", "supabase" not in low and "service_role" not in low)
check("security headers still on", r.headers.get("X-Content-Type-Options") == "nosniff")

# ── leads: the public form ──
URL = "/api/public/marketing/lead"


def post_lead(body, cl=None):
    return (cl or anon).post(URL, json=body)


A._ip_hits.clear()
MAIL.clear()
r = post_lead({"name": "Pat Builder", "company": "Pat Roofing", "email": "Pat@Example.com", "phone": "",
               "trade": "Roofing", "crew_size": "6-15", "message": "Need timesheets", "lang": "es"})
check("lead saved", r.status_code == 200 and r.json["ok"])
rows = DB.get("marketing_leads", [])
check("one row in marketing_leads", len(rows) == 1)
lead = rows[0]
check("lead fields stored", lead["name"] == "Pat Builder" and lead["email"] == "pat@example.com"
      and lead["crew_size"] == "6-15" and lead["lang"] == "es" and lead["status"] == "new" and lead["source"] == "landing")
check("owner gets an email with reply-to the lead", len(MAIL) == 1 and MAIL[0]["to"] == ["owner@example.com"]
      and "Pat Builder" in MAIL[0]["subject"])
check("lead creation is audited", any(a["action"] == "marketing.lead_created" for a in DB.get("audit_log", [])))

r = post_lead({"name": "<script>x</script>", "phone": "(281) 555-0100", "crew_size": "999", "status": "won"})
check("phone only is enough", r.status_code == 200)
last = DB["marketing_leads"][-1]
check("bad crew size dropped, status forced to new", last["crew_size"] == "" and last["status"] == "new")
check("email body escapes what the visitor typed", "<script>" not in MAIL[-1]["html"])

# ── the Hidalgo Ops website (another domain) posts to the same form ──
SITE = "https://hidalgoops.com"
_ACAO = "Access-Control-Allow-Origin"
_kept = list(DB["marketing_leads"])
A._ip_hits.clear()
for o in (SITE, "https://www.hidalgoops.com", "http://hidalgoops.com"):
    p = anon.options(URL, headers={"Origin": o, "Access-Control-Request-Method": "POST"})
    check(f"browser pre-check passes for {o}", p.status_code == 200 and p.headers.get(_ACAO) == o
          and "Content-Type" in p.headers.get("Access-Control-Allow-Headers", ""))
for o in ("https://evil.example.com", "https://hidalgoops.com.evil.example.com", "null"):
    p = anon.options(URL, headers={"Origin": o, "Access-Control-Request-Method": "POST"})
    check(f"other origin gets no permission: {o}", _ACAO not in p.headers)
r = anon.post(URL, json={"name": "Web Visitor", "phone": "281 555 0100", "message": "Best time: Morning", "source": "x"},
              headers={"Origin": SITE})
check("website lead saved and readable by the website", r.status_code == 200 and r.json["ok"] and r.headers.get(_ACAO) == SITE)
check("no cookies allowed across sites", "Access-Control-Allow-Credentials" not in r.headers)
check("website lead is marked with its source", DB["marketing_leads"][-1]["source"] == "hidalgoops.com")
check("website lead mails the owner and the business mailbox",
      set(MAIL[-1]["to"]) == {"owner@example.com", A.LEGAL_CONTACT.lower()} and "Hidalgo Ops lead" in MAIL[-1]["subject"])
r = anon.post(URL, json={"name": ""}, headers={"Origin": SITE})
check("website can read a validation error", r.status_code == 400 and r.headers.get(_ACAO) == SITE)
_n = len(DB["marketing_leads"])
r = anon.post(URL, json={"name": "Bot", "phone": "281 555 0100", "website": "x"}, headers={"Origin": SITE})
check("trap field still works from the website", r.json["ok"] and len(DB["marketing_leads"]) == _n)
for _ in range(12):
    r = anon.post(URL, json={"name": ""}, headers={"Origin": SITE})
check("per-IP limit applies and the website can read it", r.status_code == 429 and r.headers.get(_ACAO) == SITE)
check("no other public address opens to the website",
      _ACAO not in anon.options("/api/public/signup", headers={"Origin": SITE}).headers)
DB["marketing_leads"][:] = _kept
A._ip_hits.clear()

check("name required", post_lead({"email": "a@example.com"}).status_code == 400)
check("email or phone required", post_lead({"name": "No Contact"}).status_code == 400)
check("bad email refused", post_lead({"name": "X", "email": "not-an-email"}).status_code == 400)
es_err = post_lead({"name": "X", "lang": "es"}).json["error"]
check("errors in the visitor's language", "correo" in es_err)
check("refused leads not saved", len(DB["marketing_leads"]) == 2)

# honeypot: a bot fills 'website' → looks fine, nothing saved
r = post_lead({"name": "Bot", "email": "bot@example.com", "website": "http://spam.example.com"})
check("honeypot answers ok", r.status_code == 200 and r.json["ok"])
check("honeypot saves nothing", len(DB["marketing_leads"]) == 2)

# per-IP limit: 10 per hour
A._ip_hits.clear()
codes = [post_lead({"name": f"Flood {i}", "email": f"f{i}@example.com"}).status_code for i in range(11)]
check("11th lead in an hour is blocked", codes[:10] == [200] * 10 and codes[10] == 429)
A._ip_hits.clear()

# ── leads: only the platform owner sees and edits them ──
OWNER = "owner@example.com"
lst = get("/api/marketing/leads", OWNER)
check("owner sees the leads, newest first", lst.status_code == 200 and lst.json["ok"] and len(lst.json["leads"]) == 12)
check("anonymous can't list leads", anon.get("/api/marketing/leads").status_code in (401, 403))
for who in ("Hana", "Mia", "Bob"):
    check(f"{who} can't list leads", get("/api/marketing/leads", who).status_code in (401, 403))
check("company user can't edit a lead", send("PATCH", f"/api/marketing/leads/{lead['id']}", "Hana", {"status": "won"}).status_code in (401, 403))

u = send("PATCH", f"/api/marketing/leads/{lead['id']}", OWNER, {"status": "contacted", "notes": "Called Monday"})
check("owner updates status and notes", u.status_code == 200 and u.json["lead"]["status"] == "contacted"
      and u.json["lead"]["notes"] == "Called Monday")
check("update is audited", any(a["action"] == "marketing.lead_updated" for a in DB["audit_log"]))
check("bad status refused", send("PATCH", f"/api/marketing/leads/{lead['id']}", OWNER, {"status": "deleted"}).status_code == 400)
check("unknown lead is 404", send("PATCH", "/api/marketing/leads/00000000-0000-0000-0000-000000000000", OWNER, {"status": "won"}).status_code == 404)
flt = get("/api/marketing/leads?status=contacted", OWNER).json["leads"]
check("filter by status", len(flt) == 1 and flt[0]["id"] == lead["id"])
check("no delete route: leads are never deleted",
      send("DELETE", f"/api/marketing/leads/{lead['id']}", OWNER).status_code == 405 and len(DB["marketing_leads"]) == 12)

# ════════ Marketing for companies: each company sees only its own leads ════════
DB["contractor_companies"] = [
    {"slug": "paint-pro", "name": "Paint Pro LLC", "status": "active", "hubs": ["contractor", "marketing"]},
    {"slug": "fix-it", "name": "Fix It Co", "status": "active", "hubs": ["marketing"]},
    {"slug": "no-mkt", "name": "No Marketing Inc", "status": "active", "hubs": ["contractor"]},
    {"slug": "paused-co", "name": "Paused Co", "status": "paused", "hubs": ["marketing"]},
    {"slug": "demo-mkt", "name": "Demo Mkt", "status": "active", "hubs": ["marketing"], "is_demo": True},
]
for nm, co in (("Pia", "paint-pro"), ("Leo", "paint-pro"), ("Uma", "paint-pro"), ("Fred", "fix-it"), ("Nora", "no-mkt"), ("Dee", "demo-mkt")):
    DB["app_users"].append({"id": str(uuid.uuid4()), "name": nm, "username": nm.lower(), "email": f"{nm.lower()}@example.com",
                            "role": "worker", "approved": True, "password": A.hash_password(pw(nm.lower())),
                            "totp_enabled": False, "contractor_company": co})
A._ct_set_config("contractor_roles_paint-pro", {"Pia": "admin", "Leo": "lead", "Uma": "member"})
A._ct_set_config("contractor_roles_fix-it", {"Fred": "admin"})
A._ct_set_config("contractor_roles_no-mkt", {"Nora": "admin"})
A._ct_set_config("contractor_roles_demo-mkt", {"Dee": "admin"})
A.CONTRACTOR_COMPANIES.reload()
A._mkt_companies().reload()
A._ip_hits.clear()
MAIL.clear()
PP, FX = "/api/marketing/paint-pro/leads", "/api/marketing/fix-it/leads"

# public contact form of each company
check("contact form page opens (EN/ES)", anon.get("/marketing/paint-pro/contact").status_code == 200
      and "Pide una cotización" in anon.get("/marketing/paint-pro/contact?lang=es").get_data(as_text=True))
check("contact page shows the company name and the trap field", "Paint Pro LLC" in anon.get("/marketing/paint-pro/contact").get_data(as_text=True)
      and 'name="website"' in anon.get("/marketing/paint-pro/contact").get_data(as_text=True))
check("no contact form without the Marketing hub", anon.get("/marketing/no-mkt/contact").status_code == 404
      and anon.post("/api/public/marketing/no-mkt/lead", json={"name": "X", "phone": "2815550100"}).status_code == 404)
check("no contact form for a paused company", anon.get("/marketing/paused-co/contact").status_code == 404)
check("unknown or bad company: 404", anon.get("/marketing/nope/contact").status_code == 404
      and anon.post("/api/public/marketing/BAD!/lead", json={"name": "X", "phone": "2815550100"}).status_code == 404)

r = anon.post("/api/public/marketing/paint-pro/lead", json={"name": "Carla Home", "phone": "(281) 555-0111",
                                                           "trade": "Paint 2 rooms", "message": "Katy area", "lang": "es"})
check("customer sends the contact form", r.status_code == 200 and r.json["ok"])
pp_lead = next(x for x in DB["marketing_leads"] if x.get("company_slug") == "paint-pro")
check("lead saved for that company, from the contact form", pp_lead["name"] == "Carla Home" and pp_lead["source"] == "contact_form"
      and pp_lead["status"] == "new" and pp_lead["lang"] == "es")
check("company's Managers get the email (not the platform owner)", len(MAIL) == 1 and MAIL[0]["to"] == ["pia@example.com"]
      and "Carla Home" in MAIL[0]["subject"])
anon.post("/api/public/marketing/fix-it/lead", json={"name": "Tom Fixit", "email": "tom@example.com"})
fx_lead = next(x for x in DB["marketing_leads"] if x.get("company_slug") == "fix-it")
MAIL.clear()
anon.post("/api/public/marketing/demo-mkt/lead", json={"name": "Demo Lead", "phone": "2815550199"})
check("demo company: lead saved, no email sent", any(x.get("company_slug") == "demo-mkt" for x in DB["marketing_leads"]) and not MAIL)
bot = anon.post("/api/public/marketing/paint-pro/lead", json={"name": "Bot", "phone": "2815550100", "website": "spam"})
check("honeypot on the company form: looks ok, saves nothing", bot.status_code == 200
      and not any(x["name"] == "Bot" for x in DB["marketing_leads"]))
check("company form validates like the sales form", anon.post("/api/public/marketing/paint-pro/lead", json={"name": "No contact"}).status_code == 400)
A._ip_hits.clear()

# TODAY: Settings' plan guard (_saas_scope_guard) only lets client companies open Contractor, so a company's
# Manager is still refused at the door. Pending for Settings: let /marketing/ and /api/marketing/ through for
# companies with the Marketing hub (see docs/areas/marketing.md). When that lands, this check flips: update it.
check("today the plan guard still blocks client companies from Marketing (Settings pending)",
      get(PP, "pia").status_code == 403 and get(PP, "pia").json.get("error") == "Not part of your plan")

# From here, Marketing's own rules, with the plan guard set aside as if Settings had opened the path.
_guards = A.app.before_request_funcs[None]
_plan_guard = A._saas_scope_guard
_guards.remove(_plan_guard)

# who can see paint-pro's leads
pl = get(PP, "pia")
check("Paint Pro Manager sees its leads", pl.status_code == 200 and [x["name"] for x in pl.json["leads"]] == ["Carla Home"])
check("Paint Pro Leader sees them too", get(PP, "leo").status_code == 200)
check("Paint Pro plain User can't", get(PP, "uma").status_code == 403)
check("Fix It Manager can't see Paint Pro's leads", get(PP, "fred").status_code == 403)
check("Fix It sees only its own", [x["name"] for x in get(FX, "fred").json["leads"]] == ["Tom Fixit"])
check("a company without the Marketing hub can't open it", get("/api/marketing/no-mkt/leads", "nora").status_code == 403)
check("Contractor people of other companies can't", get(PP, "Hana").status_code == 403 and get(PP, "Bob").status_code == 403)
check("anonymous can't", anon.get(PP).status_code == 401)
check("company leads never show in BSynch's own sales list",
      not any(x.get("company_slug") for x in get("/api/marketing/leads", OWNER).json["leads"]))

# changing a lead: only its own company, never across companies
u = send("PATCH", f"{PP}/{pp_lead['id']}", "leo", {"status": "contacted", "notes": "Called, visit Friday"})
check("Leader updates status and notes", u.status_code == 200 and u.json["lead"]["status"] == "contacted"
      and u.json["lead"]["notes"] == "Called, visit Friday")
check("update audited with the company", any(a["action"] == "marketing.company_lead_updated" and a["detail"].get("company") == "paint-pro"
                                             for a in DB["audit_log"]))
check("Fix It can't edit a Paint Pro lead through its own address",
      send("PATCH", f"{FX}/{pp_lead['id']}", "fred", {"status": "lost"}).status_code == 404 and pp_lead["status"] == "contacted")
check("Fix It can't edit it through Paint Pro's address", send("PATCH", f"{PP}/{pp_lead['id']}", "fred", {"status": "lost"}).status_code == 403)
check("the sales-leads route can't touch a company lead",
      send("PATCH", f"/api/marketing/leads/{pp_lead['id']}", OWNER, {"status": "lost"}).status_code == 404 and pp_lead["status"] == "contacted")
check("plain User can't edit", send("PATCH", f"{PP}/{pp_lead['id']}", "uma", {"status": "won"}).status_code == 403)
check("bad status refused", send("PATCH", f"{PP}/{pp_lead['id']}", "pia", {"status": "deleted"}).status_code == 400)
check("no delete route for company leads", send("DELETE", f"{PP}/{pp_lead['id']}", "pia").status_code == 405)

# adding a lead by hand
a = send("POST", PP, "pia", {"name": "Walk-in Joe", "phone": "2815550123", "trade": "Fence repair"})
check("Manager adds a lead by hand", a.status_code == 200 and a.json["lead"]["company_slug"] == "paint-pro"
      and a.json["lead"]["source"] == "manual")
check("can't add into another company", send("POST", FX, "pia", {"name": "Sneaky", "phone": "2815550123"}).status_code == 403
      and not any(x["name"] == "Sneaky" for x in DB["marketing_leads"]))
check("company_slug in the body is ignored", send("POST", PP, "pia", {"name": "Trick", "phone": "2815550124",
                                                                     "company_slug": "fix-it"}).json["lead"]["company_slug"] == "paint-pro")
check("manual add validated", send("POST", PP, "pia", {"name": "No contact"}).status_code == 400)
check("filter by status", [x["name"] for x in get(PP + "?status=contacted", "pia").json["leads"]] == ["Carla Home"])

# the platform owner: can open any company's leads, and every visit is recorded
n_before = sum(1 for x in DB["audit_log"] if x["action"] == "marketing.owner_view")
check("owner sees Paint Pro's leads", get(PP, OWNER).status_code == 200)
check("owner's visit is audited", sum(1 for x in DB["audit_log"] if x["action"] == "marketing.owner_view") == n_before + 1)

# screens
check("company screen opens for its Manager", get("/marketing/paint-pro", "pia").status_code == 200
      and "Paint Pro LLC" in get("/marketing/paint-pro", "pia").get_data(as_text=True))
check("company screen: other company is sent home", get("/marketing/paint-pro", "fred").status_code == 302)
check("company screen: anonymous goes to sign in", "/login" in anon.get("/marketing/paint-pro").headers.get("Location", ""))
hub = get("/marketing-hub", "pia")
check("/marketing-hub sends a company Manager to its own leads", hub.status_code == 302
      and hub.headers.get("Location", "").endswith("/marketing/paint-pro"))
check("owner screen shows the platform note", "platform owner" in get("/marketing/paint-pro", OWNER).get_data(as_text=True))
check("company screen in Spanish", "Tu formulario de contacto" in get("/marketing/paint-pro?lang=es", "pia").get_data(as_text=True))

_guards.append(_plan_guard)  # put Settings' guard back
done("marketing")

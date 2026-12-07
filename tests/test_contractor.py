"""Contractor area: work orders, company isolation, client folders, invoices and the archive copy.
Run:  python tests/test_contractor.py"""
from harness import *  # noqa: F401,F403

seed()
anon = client()

# ── work orders and company isolation ──
r = send("POST", "/api/contractor/jobs", "Hana", {"title": "Fix fence", "client_name": "Lee", "client_email": "lee@example.com"})
check("manager creates a work order in her company", r.json["ok"] and r.json["job"]["company"] == "hicons")
check("empty title refused", send("POST", "/api/contractor/jobs", "Hana", {"title": " "}).status_code == 400)
mine = get("/api/contractor/jobs", "Hana").json
mine = mine.get("jobs", mine) if isinstance(mine, dict) else mine
check("Hicons sees its own work orders", any(j["id"] == "j1" for j in mine))
check("Hicons never sees Bsynch work orders", not any(j.get("company") == "bsynch" for j in mine))
theirs = get("/api/contractor/jobs", "Bob").json
theirs = theirs.get("jobs", theirs) if isinstance(theirs, dict) else theirs
check("Bsynch never sees Hicons work orders", not any(j.get("company") == "hicons" for j in theirs))
check("anonymous can't list work orders", anon.get("/api/contractor/jobs").status_code in (401, 403))
check("new client remembered in contacts", any(c.get("company") == "hicons" and c.get("name") == "Lee" for c in DB["contractor_contacts"]))
check("Newbie without a company can't create", send("POST", "/api/contractor/jobs", "Newbie", {"title": "x"}).status_code == 403)

# ── client folders (client master) ──
for nm, em in [("Dana", "dana@newmark.example"), ("Zack", "zack@newmark.example"), ("Joe", "joe@gmail.com")]:
    send("POST", "/api/contractor/jobs", "Hana", {"title": "CF " + nm, "client_name": nm, "client_email": em})
cf = get("/api/contractor/hicons/client-folders", "Mia").json
check("folders: user can read, not edit", cf["ok"] and cf["folders"] == [] and cf["can_edit"] is False and any(c["name"] == "Dana" for c in cf["clients"]))
check("folders: user cannot create", send("POST", "/api/contractor/hicons/client-folders", "Mia", {"name": "X", "color": "#ff0000"}).status_code == 403)
check("folders: other company blocked", get("/api/contractor/hicons/client-folders", "Bob").status_code == 403)
r = send("POST", "/api/contractor/hicons/client-folders", "Hana", {"name": "  Newmark   Homes ", "color": "#2563EB"})
check("folders: manager creates", r.json["ok"] and r.json["folder"]["name"] == "Newmark Homes" and r.json["folder"]["color"] == "#2563eb")
fid = r.json["folder"]["id"]
check("folders: duplicate name", send("POST", "/api/contractor/hicons/client-folders", "Hana", {"name": "newmark homes"}).status_code == 409)
check("folders: bad colour", send("POST", "/api/contractor/hicons/client-folders", "Hana", {"name": "Y", "color": "red"}).status_code == 400)
check("folders: empty name", send("POST", "/api/contractor/hicons/client-folders", "Hana", {"name": "  "}).status_code == 400)
cl = {c["name"]: c["id"] for c in get("/api/contractor/hicons/client-folders", "Hana").json["clients"]}
r = send("PATCH", "/api/contractor/hicons/client-folders/" + fid, "Hana", {"name": "Newmark", "color": "#7c3aed", "client_ids": [cl["Dana"], "not-mine"]})
cf = get("/api/contractor/hicons/client-folders", "Hana").json
check("folders: rename + recolour + assign", r.json["ok"] and cf["folders"][0]["name"] == "Newmark" and cf["folders"][0]["color"] == "#7c3aed"
      and [c["name"] for c in cf["clients"] if c["folder_id"] == fid] == ["Dana"] and cf["can_edit"])
send("PATCH", "/api/contractor/hicons/client-folders/" + fid, "Hana", {"client_ids": [cl["Zack"]]})
cf = get("/api/contractor/hicons/client-folders", "Hana").json
check("folders: assignment replaces", [c["name"] for c in cf["clients"] if c["folder_id"] == fid] == ["Zack"])
send("POST", "/api/contractor/jobs", "Hana", {"title": "CF new", "client_name": "Pham", "client_email": "pham@newmark.example"})
send("POST", "/api/contractor/jobs", "Hana", {"title": "CF new2", "client_name": "Ann", "client_email": "ann@gmail.com"})
byn = {c["name"]: c["folder_id"] for c in get("/api/contractor/hicons/client-folders", "Hana").json["clients"]}
check("folders: new client with same company domain is filed", byn.get("Pham") == fid)
check("folders: gmail client not guessed", byn.get("Ann") is None)
check("folders: user cannot edit", send("PATCH", "/api/contractor/hicons/client-folders/" + fid, "Mia", {"name": "Z"}).status_code == 403)
check("folders: unknown folder 404", send("PATCH", "/api/contractor/hicons/client-folders/nope", "Hana", {"name": "Z"}).status_code == 404)
check("folders: delete keeps clients", send("DELETE", "/api/contractor/hicons/client-folders/" + fid, "Hana", None).json["ok"]
      and get("/api/contractor/hicons/client-folders", "Hana").json["folders"] == []
      and all(c.get("folder_id") is None for c in DB["contractor_contacts"] if c.get("company") == "hicons"))

# ── invoices ──
check("invoice: unfinished job refused", send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": "j1"}).status_code == 409)
send("PATCH", "/api/contractor/jobs/j1", "Hana", {"progress_pct": 100})
j1 = [j for j in DB["contractor_jobs"] if j["id"] == "j1"][0]
j1["service_price"] = 0
check("invoice: no price refused", send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": "j1"}).status_code == 409)
j1["service_price"] = 850
check("invoice: user without invoicing permission refused", send("POST", "/api/contractor/hicons/invoices", "Mia", {"job_id": "j1"}).status_code == 403)
check("invoice: other company refused", send("POST", "/api/contractor/hicons/invoices", "Bob", {"job_id": "j1"}).status_code == 403)
r = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": "j1"})
check("invoice: finished, priced job gets a numbered invoice", r.json.get("ok") and r.json["invoice"]["invoice_number"].startswith("H"))
inv2 = r.json["invoice"]
check("invoice: second invoice for the same job refused", send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": "j1"}).status_code == 409)
check("invoice: Bsynch can't open a Hicons invoice", get("/api/contractor/invoices/" + inv2["id"], "Bob").status_code == 403)

# ── archive copy of sent invoices ──
check("archive email validated", send("POST", "/api/contractor/hicons/profile", "Hana", {"archive_email": "not-an-email"}).status_code == 400)
check("archive email saved", send("POST", "/api/contractor/hicons/profile", "Hana", {"archive_email": "Archive@Hicons.example"}).json["ok"])
MAIL.clear()
r = send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "cc": ["a@example.com"]})
cp = [m for m in MAIL if m["to"] == ["archive@hicons.example"]]
check("sent invoice copied to the archive inbox, client never sees it",
      r.json["ok"] and len(cp) == 1 and "[Copy] Invoice" in cp[0]["subject"] and "c@example.com" in cp[0]["html"]
      and all("archive@hicons.example" not in (m["to"] + m["cc"]) for m in MAIL if m not in cp))
cl = [m for m in MAIL if m["to"] == ["c@example.com"]]
att = (cl[0]["attachments"] if cl else []) or [("", b"", "")]
check("invoice email carries the invoice as a PDF attachment",
      att[0][0].endswith(".pdf") and att[0][2] == "application/pdf" and att[0][1][:5] == b"%PDF-" and "attached to this email as a PDF" in cl[0]["html"])
check("archive copy carries the PDF too", cp and cp[0]["attachments"] and cp[0]["attachments"][0][1][:5] == b"%PDF-")
_odd = A._ct_invoice_pdf({"invoice_number": "H<1>", "items": [{"description": "Piso & baño 中文 \U0001F600\n" + "línea larga " * 400, "qty": 2.5,
                                                               "amount": 10, "total": 25}] * 40,
                         "company_snapshot": {"display_name": "Test & Co", "logo": "data:image/png;base64,bad"}, "discount": 1, "tax": 2})
check("invoice PDF survives odd text, a broken logo and many pages", _odd and _odd[:5] == b"%PDF-")
inv_row = [x for x in DB["contractor_invoices"] if x["id"] == inv2["id"]][0]
check("sent invoice is marked sent with a public link", inv_row.get("status") == "sent" and inv_row.get("public_token"))
pub = anon.get("/api/public/invoice/" + inv_row["public_token"])
check("client opens the invoice from the link without signing in", pub.status_code == 200 and pub.json.get("ok", True))
check("a made-up link finds nothing", anon.get("/api/public/invoice/" + "x" * 24).status_code == 404)
send("POST", "/api/contractor/hicons/profile", "Hana", {"archive_email": ""})
MAIL.clear()
send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("no archive email, no copy", len(MAIL) == 1)

# ── already sent: sending again needs a confirmation ──
MAIL.clear()
r = send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"]})
check("resend: an invoice already sent is not emailed again by mistake", r.status_code == 409 and r.json.get("already_sent") and not MAIL)
r = send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("resend: goes out again once confirmed, and the history says so", r.json["ok"] and len(MAIL) == 1
      and [x for x in DB["contractor_invoices"] if x["id"] == inv2["id"]][0]["status_history"][-1]["note"].startswith("Sent again"))
check("resend: other company still blocked", send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Bob", {"to": ["c@example.com"], "resend": True}).status_code == 403)

# ── each company's own web address (hicons.bsynch.com) ──
pr = get("/api/contractor/hicons/profile", "Hana").json
check("web address: settings show the company's own address", pr["web_address"] == "https://hicons.bsynch.com/" and pr["web_ready"])
check("web address: a User can't turn it on", send("POST", "/api/contractor/hicons/profile", "Mia", {"web_address_on": True}).status_code == 403)
check("web address: other company can't touch it", send("POST", "/api/contractor/hicons/profile", "Bob", {"web_address_on": True}).status_code == 403)
MAIL.clear()
send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("web address off: invoice link stays on the current host", MAIL and "https://hicons.bsynch.com/i/" not in MAIL[0]["html"])
check("web address: Manager turns it on", send("POST", "/api/contractor/hicons/profile", "Hana", {"web_address_on": True}).json["ok"])
MAIL.clear()
send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("web address on: invoice email links to hicons.bsynch.com", MAIL and "https://hicons.bsynch.com/i/" + inv_row["public_token"] in MAIL[0]["html"])
check("web address on: invite link uses it too", get("/api/contractor/hicons/admin/invite", "Hana").json.get("url", "").startswith("https://hicons.bsynch.com/join/hicons/"))
check("web address on: the client's link opens there", A.app.test_client().get("/api/public/invoice/" + inv_row["public_token"],
                                                                                base_url="https://hicons.bsynch.com").status_code == 200)
DB["bsynch_companies"].append({"id": "co-x", "slug": "hicons", "status": "active", "supabase_url": "https://other-db.example.com", "supabase_key": "k"})
A._co_cache_ts = 0
check("web address: refused if that subdomain points to another database",
      send("POST", "/api/contractor/hicons/profile", "Hana", {"web_address_on": False}).json["ok"]
      and send("POST", "/api/contractor/hicons/profile", "Hana", {"web_address_on": True}).status_code == 409)
MAIL.clear()
send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("web address: miswired subdomain never used for links", MAIL and "hicons.bsynch.com" not in MAIL[0]["html"])
DB["bsynch_companies"][:] = [c for c in DB["bsynch_companies"] if c.get("id") != "co-x"]
A._co_cache, A._co_cache_ts = {}, 0

# ── sales tax, discount and due dates ──
import datetime as _d
_today = _d.date.today()
check("tax: over 30% refused", send("POST", "/api/contractor/hicons/profile", "Hana", {"tax_rate": 31}).status_code == 400)
check("tax: not a number refused", send("POST", "/api/contractor/hicons/profile", "Hana", {"tax_rate": "abc"}).status_code == 400)
check("tax: company rate and days to pay saved", send("POST", "/api/contractor/hicons/profile", "Hana", {"tax_rate": 8.25, "terms_days": 30}).json["ok"])
jt = send("POST", "/api/contractor/jobs", "Hana", {"title": "Tax job", "client_name": "Tess", "client_email": "tess@example.com"}).json["job"]
send("PATCH", "/api/contractor/jobs/" + jt["id"], "Hana", {"progress_pct": 100})
[x for x in DB["contractor_jobs"] if x["id"] == jt["id"]][0]["service_price"] = 1000
r = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": jt["id"]})
it = [x for x in DB["contractor_invoices"] if x["id"] == r.json["invoice"]["id"]][0]
check("tax: new invoice adds the company's sales tax", it["subtotal"] == 1000 and it["tax_rate"] == 8.25 and it["tax"] == 82.5 and it["total"] == 1082.5)
check("due: new invoice due in the company's days to pay", it["due_date"] == (_today + _d.timedelta(days=30)).isoformat())
r = send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"discount": 100})
check("discount: total = (subtotal − discount) + tax", r.json["ok"] and r.json["invoice"]["total"] == 974.25 and r.json["invoice"]["tax"] == 74.25)
check("discount: never more than the subtotal", send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"discount": 5000}).json["invoice"]["total"] == 0)
send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"discount": 100})
check("tax: invoice rate over 30% refused", send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"tax_rate": 40}).status_code == 400)
check("discount: negative refused", send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"discount": -5}).status_code == 400)
check("due: before the invoice date refused", send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana",
                                                    {"due_date": (_today - _d.timedelta(days=1)).isoformat()}).status_code == 400)
r = send("PATCH", "/api/contractor/invoices/" + it["id"], "Hana", {"invoice_date": (_today + _d.timedelta(days=2)).isoformat()})
check("due: a new invoice date moves the due date too", r.json["invoice"]["due_date"] == (_today + _d.timedelta(days=32)).isoformat())
check("tax: a User can't edit invoices", send("PATCH", "/api/contractor/invoices/" + it["id"], "Mia", {"tax_rate": 0}).status_code == 403)
it.update({"status": "sent", "sent_at": (_today - _d.timedelta(days=40)).isoformat() + "T12:00:00Z",
           "invoice_date": (_today - _d.timedelta(days=40)).isoformat(), "due_date": (_today - _d.timedelta(days=10)).isoformat(), "public_token": "t" * 24})
lst = {x["id"]: x for x in get("/api/contractor/hicons/invoices", "Hana").json}
check("overdue: past its due date shows days late", lst[it["id"]]["overdue_days"] in (9, 10, 11))
inv_row.update({"status": "sent", "sent_at": (_today - _d.timedelta(days=3)).isoformat() + "T12:00:00Z",
                "invoice_date": (_today - _d.timedelta(days=3)).isoformat(), "due_date": (_today - _d.timedelta(days=3)).isoformat()})
lst = {x["id"]: x for x in get("/api/contractor/hicons/invoices", "Hana").json}
check("overdue: due on receipt waits for the reminder days", lst[inv_row["id"]]["overdue_days"] is None)
inv_row["sent_at"] = (_today - _d.timedelta(days=20)).isoformat() + "T12:00:00Z"
lst = {x["id"]: x for x in get("/api/contractor/hicons/invoices", "Hana").json}
check("overdue: due on receipt, unpaid 15+ days after sending", lst[inv_row["id"]]["overdue_days"] == 20)
it["status"] = "paid"
check("overdue: paid invoices are never late", {x["id"]: x for x in get("/api/contractor/hicons/invoices", "Hana").json}[it["id"]]["overdue_days"] is None)
it["status"] = "sent"
dash = {x["id"]: x for x in get("/api/contractor/hicons/dashboard", "Hana").json["invoices"]}
check("overdue: the dashboard uses the same rule", dash[it["id"]]["overdue_days"] is not None)
pub = anon.get("/api/public/invoice/" + "t" * 24).json["invoice"]
check("tax: the client's link shows discount, tax and due date", pub["tax"] == 74.25 and pub["discount"] == 100 and pub["due_date"])
MAIL.clear()
send("POST", "/api/contractor/invoices/" + it["id"] + "/send", "Hana", {"to": ["tess@example.com"], "resend": True})
check("tax: the invoice email lists discount and sales tax", MAIL and "Sales tax (8.25%)" in MAIL[0]["html"] and "Discount" in MAIL[0]["html"])

r = send("POST", "/api/contractor/hicons/estimates", "Hana", {"title": "Deck", "client_name": "Tess", "items": [{"description": "Deck boards", "qty": 2, "amount": 500}]})
est = [x for x in DB["contractor_estimates"] if x["id"] == r.json["estimate"]["id"]][0]
check("tax: new estimate starts with the company's rate", est["tax_rate"] == 8.25 and est["total"] == 1082.5)
r = send("PATCH", "/api/contractor/estimates/" + est["id"], "Hana", {"discount": 100})
check("discount: estimate total recomputed with its saved lines", r.json["ok"] and r.json["estimate"]["total"] == 974.25 and len(r.json["estimate"]["items"]) == 1)
est["status"] = "accepted"
r = send("POST", "/api/contractor/estimates/" + est["id"] + "/convert", "Hana", {})
jc = [x for x in DB["contractor_jobs"] if x["id"] == r.json["job"]["id"]][0]
check("estimate → work order keeps the price before tax", jc["service_price"] == 1000)
send("PATCH", "/api/contractor/jobs/" + jc["id"], "Hana", {"progress_pct": 100})
r = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": jc["id"]})
ic = [x for x in DB["contractor_invoices"] if x["id"] == r.json["invoice"]["id"]][0]
check("estimate → invoice bills the same discount and tax the client accepted", ic["discount"] == 100 and ic["tax_rate"] == 8.25 and ic["total"] == 974.25)
send("POST", "/api/contractor/hicons/profile", "Hana", {"tax_rate": 0, "terms_days": 0})
jz = send("POST", "/api/contractor/jobs", "Hana", {"title": "No tax job", "client_name": "Zed"}).json["job"]
send("PATCH", "/api/contractor/jobs/" + jz["id"], "Hana", {"progress_pct": 100})
[x for x in DB["contractor_jobs"] if x["id"] == jz["id"]][0]["service_price"] = 300
iz_id = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": jz["id"]}).json["invoice"]["id"]
iz = [x for x in DB["contractor_invoices"] if x["id"] == iz_id][0]
check("tax 0%: invoice total unchanged, due on receipt", iz["total"] == 300 and iz["tax"] == 0 and iz["due_date"] == _today.isoformat())

# ── Completed folder: move finished work orders out of the way, reactivate later ──
ja = send("POST", "/api/contractor/jobs", "Hana", {"title": "Archive me", "client_name": "Ari"}).json["job"]
check("completed folder: unfinished work order refused", send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Hana", {"archived": True}).status_code == 409)
send("PATCH", "/api/contractor/jobs/" + ja["id"], "Hana", {"progress_pct": 100, "status": "completed"})
r = send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Mia", {"archived": True})
row = [x for x in DB["contractor_jobs"] if x["id"] == ja["id"]][0]
check("completed folder: a 100% work order moves there (anyone in the company)", r.json["ok"] and row.get("archived_at") and row.get("archived_by") == "Mia")
check("completed folder: other company blocked", send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Bob", {"archived": False}).status_code in (403, 404))
check("completed folder: still listed, never deleted", any(x["id"] == ja["id"] and x.get("archived_at") for x in get("/api/contractor/jobs", "Hana").json))
r = send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Hana", {"archived": False})
check("completed folder: reactivate brings it back", r.json["ok"] and not row.get("archived_at"))
send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Hana", {"archived": True})
send("PATCH", "/api/contractor/jobs/" + ja["id"], "Hana", {"progress_pct": 60})
check("completed folder: going under 100% takes it out by itself", not row.get("archived_at"))
send("PATCH", "/api/contractor/jobs/" + ja["id"], "Hana", {"progress_pct": 100, "status": "completed"})
send("POST", "/api/contractor/jobs/" + ja["id"] + "/archive", "Hana", {"archived": True})
send("POST", "/api/contractor/jobs/" + ja["id"] + "/finish", "Hana", {"done": False})
check("completed folder: reopening takes it out too", not row.get("archived_at"))
check("completed folder: history keeps track", any("Completed" in (v.get("description") or "") for v in DB["job_visits"] if v.get("job_id") == ja["id"]))

# ── resend several invoices at once (e.g. after connecting Gmail) ──
_sent = [x for x in DB["contractor_invoices"] if x.get("company") == "hicons" and x.get("sent_to") and x.get("status") != "paid"][:1]
_new = send("POST", "/api/contractor/jobs", "Hana", {"title": "Resend job", "client_name": "Rae", "client_email": "rae@example.com"}).json["job"]
send("PATCH", "/api/contractor/jobs/" + _new["id"], "Hana", {"progress_pct": 100})
[x for x in DB["contractor_jobs"] if x["id"] == _new["id"]][0]["service_price"] = 200
_unsent = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": _new["id"]}).json["invoice"]["id"]
_nomail = send("POST", "/api/contractor/jobs", "Hana", {"title": "No mail job", "client_name": "Nomail"}).json["job"]
send("PATCH", "/api/contractor/jobs/" + _nomail["id"], "Hana", {"progress_pct": 100})
[x for x in DB["contractor_jobs"] if x["id"] == _nomail["id"]][0]["service_price"] = 100
_nm = send("POST", "/api/contractor/hicons/invoices", "Hana", {"job_id": _nomail["id"]}).json["invoice"]
MAIL.clear()
ids = [x["id"] for x in _sent] + [_unsent, _nm["id"]]
r = send("POST", "/api/contractor/hicons/invoices/resend", "Hana", {"ids": ids})
check("resend: sends the selected ones, skips the one with no email", r.json["ok"] and r.json["queued"] == len(ids) - 1 and r.json["skipped"] == [_nm["invoice_number"]])
check("resend: a sent invoice goes again to the same person", not _sent or any(m["to"] == [_sent[0]["sent_to"]] for m in MAIL))
check("resend: a never-sent invoice goes to the work order's client email", any(m["to"] == ["rae@example.com"] for m in MAIL)
      and [x for x in DB["contractor_invoices"] if x["id"] == _unsent][0].get("status") == "sent")
check("resend: a User without invoicing can't", send("POST", "/api/contractor/hicons/invoices/resend", "Mia", {"ids": ids}).status_code == 403)
check("resend: other company can't", send("POST", "/api/contractor/hicons/invoices/resend", "Bob", {"ids": ids}).status_code == 403)
MAIL.clear()
r = send("POST", "/api/contractor/bsynch/invoices/resend", "Bob", {"ids": ids})
check("resend: ids of another company are ignored", r.status_code == 403 or (r.json.get("queued") == 0 and not MAIL))
check("resend: nothing selected", send("POST", "/api/contractor/hicons/invoices/resend", "Hana", {"ids": []}).status_code == 400)

# ── estimate drafted by AI from a pasted email (nothing saved) ──
import json as _json, types as _types
_AI_CALLS = []
class _FakeMsgs:
    def create(self, **kw):
        _AI_CALLS.append(kw)
        body = {"title": "Bathroom repaint", "client_name": "Lia Gomez", "client_email": "LIA@example.com",
                "location": "12 Oak St", "notes": "Needs it before Friday",
                "items": [{"description": "Paint bathroom walls", "qty": 1, "amount": 0},
                          {"description": "Replace caulk", "qty": 0, "amount": 45}]}
        return _types.SimpleNamespace(stop_reason="end_turn", content=[_types.SimpleNamespace(type="text", text=_json.dumps(body))])
_saved_ai = A._ANTHROPIC_CLIENT
A._ANTHROPIC_CLIENT = _types.SimpleNamespace(beta=_types.SimpleNamespace(messages=_FakeMsgs()))
n_est = len(DB["contractor_estimates"])
email = "Hi, this is Lia Gomez (lia@example.com). Can you repaint my bathroom at 12 Oak St and redo the caulk? Before Friday please."
r = send("POST", "/api/contractor/hicons/estimates/ai-draft", "Hana", {"text": email})
d = r.json
check("ai draft: fills title, client, email, address and lines", d["ok"] and d["client_name"] == "Lia Gomez" and d["client_email"] == "lia@example.com"
      and d["location"] == "12 Oak St" and len(d["items"]) == 2 and d["notes"])
check("ai draft: unknown price stays 0, bad qty becomes 1", d["items"][0]["amount"] == 0 and d["items"][1]["qty"] == 1 and d["items"][1]["amount"] == 45)
check("ai draft: nothing is saved", len(DB["contractor_estimates"]) == n_est)
check("ai draft: the pasted text is sent as data, with a no-invented-prices rule", "Never invent prices" in _AI_CALLS[-1]["system"] and email in _AI_CALLS[-1]["messages"][0]["content"])
check("ai draft: empty text refused", send("POST", "/api/contractor/hicons/estimates/ai-draft", "Hana", {"text": "hi"}).status_code == 400)
check("ai draft: other company blocked", send("POST", "/api/contractor/hicons/estimates/ai-draft", "Bob", {"text": email}).status_code == 403)
check("ai draft: signed-out blocked", anon.post("/api/contractor/hicons/estimates/ai-draft", json={"text": email}).status_code in (401, 403))
A._ANTHROPIC_CLIENT = None
check("ai draft: clear message when AI is not set up", send("POST", "/api/contractor/hicons/estimates/ai-draft", "Hana", {"text": email}).status_code == 503)
A._ANTHROPIC_CLIENT = _saved_ai

# ── demo companies: sample clients never get email, but the demo flow reads "Sent" ──
_rows_before = list(DB.get("contractor_companies") or [])
DB.setdefault("contractor_companies", []).append(
    {"slug": "demo-co-test", "name": "Demo Co Test", "status": "active", "hubs": ["contractor"], "is_demo": True})
A.CONTRACTOR_COMPANIES.reload()
MAIL.clear()
with A.app.test_request_context("/"):
    ok, err = A._ct_mail("demo-co-test", "invoice", ["kevin@example.com"], ["office@example.com"], "Invoice X", "<p>x</p>")
    ok2, _ = A._ct_mail("hicons", "invoice", ["kevin@example.com"], [], "Invoice Y", "<p>y</p>")
log = [x for x in DB["contractor_mail_log"] if x.get("company") == "demo-co-test"]
check("demo: sending to sample addresses counts as sent, no error", ok and err is None)
check("demo: nothing is actually emailed to sample addresses", not any("Invoice X" in m["subject"] for m in MAIL))
check("demo: the Mail room log says demo, not sent", log and log[-1]["status"] == "demo")
check("demo rule never applies to a real company", any("Invoice Y" in m["subject"] for m in MAIL))
DB["contractor_companies"][:] = _rows_before
A.CONTRACTOR_COMPANIES.reload()

# ── PWA opens on Projects ──
r = get("/contractor/hicons?source=pwa", "Hana")
check("app icon opens the Projects screen", r.status_code in (301, 302) and "/contractor/projects" in r.headers.get("Location", ""))

# ── Connect Gmail: invoices go out from the company's own Gmail ──
from urllib.parse import urlparse, parse_qs
check("gmail: hidden while the server has no Google keys", get("/api/contractor/hicons/gmail", "Hana").json.get("available") is False)
A.GOOGLE_OAUTH_CLIENT_ID, A.GOOGLE_OAUTH_CLIENT_SECRET = "cid.apps.googleusercontent.com", "test-secret"
st = get("/api/contractor/hicons/gmail", "Hana").json
check("gmail: the Manager can connect", st["available"] and st["can_connect"] and not st["connected"])
check("gmail: a User can't see or start it", get("/api/contractor/hicons/gmail", "Mia").status_code == 403
      and get("/contractor/hicons/gmail/connect", "Mia").status_code == 403)
check("gmail: another company's leader can't start it for Hicons", get("/contractor/hicons/gmail/connect", "Bob").status_code == 403)
r = get("/contractor/hicons/gmail/connect", "Hana")
loc = urlparse(r.headers.get("Location", ""))
q = {k: v[0] for k, v in parse_qs(loc.query).items()}
check("gmail: connect sends the Manager to Google asking only to send",
      r.status_code == 302 and loc.netloc == "accounts.google.com" and "gmail.send" in q.get("scope", "")
      and "gmail.readonly" not in q.get("scope", "") and q.get("access_type") == "offline"
      and q.get("redirect_uri", "").endswith("/contractor/gmail/callback"))
r = get("/contractor/gmail/callback?code=abc&state=forged", "Hana")
check("gmail: a forged answer is refused", r.status_code == 302 and "gmail=connected" not in r.headers.get("Location", "")
      and not DB.get("contractor_mail_accounts") and not GOOGLE["calls"])
r = get("/contractor/gmail/callback?code=abc&state=" + q["state"], "Bob")
check("gmail: the answer only works for the Manager who started it", "gmail=connected" not in r.headers.get("Location", "")
      and not DB.get("contractor_mail_accounts"))
r = get("/contractor/hicons/gmail/connect", "Hana")
q = {k: v[0] for k, v in parse_qs(urlparse(r.headers["Location"]).query).items()}
r = get("/contractor/gmail/callback?code=abc&state=" + q["state"], "Hana")
row = (DB.get("contractor_mail_accounts") or [{}])[0]
check("gmail: connected and saved for Hicons only", "gmail=connected" in r.headers.get("Location", "")
      and row.get("company") == "hicons" and row.get("email") == "office@hicons.example")
check("gmail: the Google key is stored encrypted, never in clear text", "1//refresh-test" not in str(row)
      and A._ct_gmail_fernet().decrypt(row["refresh_token_enc"].encode()) == b"1//refresh-test")
check("gmail: the same answer can't be used twice", "gmail=connected" not in
      get("/contractor/gmail/callback?code=abc&state=" + q["state"], "Hana").headers.get("Location", ""))
st = get("/api/contractor/hicons/gmail", "Hana").json
check("gmail: status shows the address, never the key", st["connected"] and st["email"] == "office@hicons.example"
      and "refresh_token_enc" not in st)
check("gmail: connecting is in the audit log", any(a.get("action") == "gmail.connected" for a in DB.get("audit_log", [])))

MAIL.clear(); GOOGLE["sent"] = []
r = send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
raw = (GOOGLE["sent"] or [""])[0]
check("gmail: the invoice goes out from the company's Gmail with the PDF, not from BSynch",
      r.json["ok"] and len(GOOGLE["sent"]) == 1 and "office@hicons.example" in raw.split("\n\n", 1)[0]
      and "application/pdf" in raw and not [m for m in MAIL if m["to"] == ["c@example.com"]])
log = [x for x in DB.get("contractor_mail_log", []) if x.get("kind") == "invoice"][-1]
check("gmail: the mail room says it went by Gmail", log.get("via") == "gmail" and log.get("status") == "sent")
GOOGLE["sent"] = []
A._ct_mail("bsynch", "invoice", ["d@example.com"], [], "Invoice X", "<p>x</p>")
check("gmail: another company's mail never uses Hicons' Gmail", not GOOGLE["sent"] and MAIL and MAIL[-1]["to"] == ["d@example.com"])
A._ct_mail("hicons", "alert:job_finished", ["a@example.com"], [], "Alert", "<p>x</p>")
check("gmail: internal alerts keep coming from BSynch", not GOOGLE["sent"])

GOOGLE["send_fail"] = True; MAIL.clear()
r = send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
log = [x for x in DB.get("contractor_mail_log", []) if x.get("kind") == "invoice"][-1]
st = get("/api/contractor/hicons/gmail", "Hana").json
check("gmail: if Google refuses, the invoice still goes out from BSynch and the Manager sees why",
      r.json["ok"] and [m for m in MAIL if m["to"] == ["c@example.com"]] and log.get("via", "").startswith("gmail>")
      and "Gmail failed" in (log.get("error") or "") and st.get("last_error"))
GOOGLE["send_fail"] = False

check("gmail: a User can't disconnect it", send("POST", "/api/contractor/hicons/gmail/disconnect", "Mia").status_code == 403)
check("gmail: another company can't disconnect it", send("POST", "/api/contractor/hicons/gmail/disconnect", "Bob").status_code == 403)
GOOGLE["calls"].clear()
r = send("POST", "/api/contractor/hicons/gmail/disconnect", "Hana")
check("gmail: the Manager disconnects it and Google is told", r.json["ok"] and not DB.get("contractor_mail_accounts")
      and any(c[1].endswith("/revoke") for c in GOOGLE["calls"]))
MAIL.clear(); GOOGLE["sent"] = []
send("POST", "/api/contractor/invoices/" + inv2["id"] + "/send", "Hana", {"to": ["c@example.com"], "resend": True})
check("gmail: after disconnecting, invoices go out from BSynch again", not GOOGLE["sent"] and [m for m in MAIL if m["to"] == ["c@example.com"]])

r = get("/contractor/hicons/gmail/connect", "Hana")
q = {k: v[0] for k, v in parse_qs(urlparse(r.headers["Location"]).query).items()}
GOOGLE["scope"] = False
r = get("/contractor/gmail/callback?code=abc&state=" + q["state"], "Hana")
check("gmail: unticking 'send email' at Google saves nothing", "gmail=noscope" in r.headers.get("Location", "") and not DB.get("contractor_mail_accounts"))
GOOGLE["scope"] = True
A.GOOGLE_OAUTH_CLIENT_ID = A.GOOGLE_OAUTH_CLIENT_SECRET = ""

done("contractor")

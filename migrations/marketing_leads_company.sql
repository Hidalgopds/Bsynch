-- Marketing for companies (2026-12-06): each company with the Marketing hub keeps its own leads.
-- Idempotent: safe to run more than once. Only in the main project (wanfpiogchwttsippekm).
--
-- company_slug = the company that owns the lead (contractor_companies.slug).
-- NULL = BSynch's own sales leads from bsynch.com (every row that exists today stays that way).
-- The old column "company" keeps meaning the lead's own business name (sales form); it is not the owner.

alter table public.marketing_leads add column if not exists company_slug text;

create index if not exists marketing_leads_company_idx
  on public.marketing_leads (company_slug, created_at desc);

-- Same rule as before: only the server (service key) reads and writes. RLS on, no policies.
alter table public.marketing_leads enable row level security;

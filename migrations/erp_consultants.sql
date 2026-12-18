-- ERP multi-company, step 2 (ERP conversation, 2026-12-18). Idempotent. Main project only.
-- Apply BEFORE deploying the code that sets ERP_SEPARATED = True.

-- 1) contacts.company now means the ERP company that owns the row (step 1 added it with that meaning,
--    but the screen also used "company" for the contact's own firm). The firm moves to organization.
alter table public.contacts add column if not exists organization text;

-- 2) Log summaries per ERP company (the old functions read every company's daily_log).
create or replace function public.erp_latest_internal_job_nos(p_company text)
returns table("position" text, internal_job_no text)
language sql stable security definer set search_path to 'public'
as $$
  select distinct on (position) position, internal_job_no
  from daily_log
  where company = p_company
  order by position, created_at desc;
$$;

create or replace function public.erp_latest_progress(p_company text)
returns table("position" text, area_phase text, progress_pct double precision)
language sql stable security definer set search_path to 'public'
as $$
  select distinct on (position, area_phase) position, area_phase, progress_pct
  from daily_log
  where progress_pct is not null and company = p_company
  order by position, area_phase, created_at desc;
$$;

-- Only the server (service role) calls them
revoke all on function public.erp_latest_internal_job_nos(text) from public, anon, authenticated;
revoke all on function public.erp_latest_progress(text) from public, anon, authenticated;
grant execute on function public.erp_latest_internal_job_nos(text) to service_role;
grant execute on function public.erp_latest_progress(text) to service_role;

-- 3) Speeds up the per-company crew lists (ERP people are accounts in app_users)
create index if not exists app_users_contractor_company_idx on public.app_users (contractor_company);

-- Not done here on purpose: the temporary DEFAULT 'tdg' on the 22 ERP tables stays until Settings
-- confirms nothing else writes ERP rows without a company (the server now always sets it).

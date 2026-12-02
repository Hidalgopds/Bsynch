-- Connect Gmail (2026-12-02): each contractor company can send its invoices, reminders and
-- estimates from its own Gmail. One row per company. The Google refresh token is stored
-- encrypted by the server (Fernet); the database never sees it in clear text.
-- Idempotent: safe to run more than once.

create table if not exists public.contractor_mail_accounts (
  company           text        not null,
  provider          text        not null default 'gmail',
  email             text        not null,
  refresh_token_enc text        not null,
  connected_by      text,
  connected_at      timestamptz not null default now(),
  last_used_at      timestamptz,
  last_error        text,
  last_error_at     timestamptz,
  created_at        timestamptz not null default now(),
  primary key (company, provider)
);

-- Only the server (service key) reads and writes it: RLS on, no policies.
alter table public.contractor_mail_accounts enable row level security;
revoke all on public.contractor_mail_accounts from anon, authenticated;

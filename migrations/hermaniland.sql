-- Hermaniland (football draft game, Home Lab, 2026-12-28). Main project only. Idempotent.
-- Only the server (service key) reads or writes: RLS on, no policies.

-- Games being played, so that a restart or a new version of the app doesn't lose them.
-- They are temporary: the app removes the ones nobody has touched for 7 days.
create table if not exists public.hermaniland_rooms (
  code text primary key,
  status text not null,
  state jsonb not null,
  updated_at timestamptz not null default now()
);
alter table public.hermaniland_rooms enable row level security;
create index if not exists hermaniland_rooms_updated_idx on public.hermaniland_rooms (updated_at);

-- Finished games of the family (only games created by the family are kept here). Never deleted by the app.
create table if not exists public.hermaniland_results (
  id uuid primary key default gen_random_uuid(),
  scope text not null,                 -- 'main' = the owner's family; otherwise the client family's id
  room_code text not null,
  game integer not null default 1,     -- 2, 3... = rematches in the same room
  mode text not null,                  -- open | cards
  format text not null,                -- league | cup
  champion_name text not null,
  champion_team text not null,
  champion_ai boolean not null default false,
  teams jsonb not null,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
alter table public.hermaniland_results enable row level security;
create index if not exists hermaniland_results_scope_idx on public.hermaniland_results (scope, created_at desc);

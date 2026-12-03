-- 3D Print hub (owner's personal hub, 2026-12-03). Main project only. Idempotent.
-- Only the server (service key) reads or writes: RLS on, no policies. Files go to a private bucket.

create table if not exists public.print3d_projects (
  id uuid primary key default gen_random_uuid(),
  owner text not null,
  name text not null,
  notes text not null default '',
  fit jsonb not null default '{}'::jsonb,       -- the size that fit best on the owner's printer (hole, cross_w)
  archived boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.print3d_projects enable row level security;

create table if not exists public.print3d_files (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.print3d_projects(id) on delete restrict,
  filename text not null,
  kind text not null,                           -- photo | model | doc
  mime text not null,
  size integer not null default 0,
  storage_path text not null,                   -- path inside the print3d bucket
  source text not null default 'upload',        -- upload | generated
  uploaded_by text,
  created_at timestamptz not null default now()
);
alter table public.print3d_files enable row level security;
create index if not exists print3d_files_project_idx on public.print3d_files (project_id, created_at desc);

insert into storage.buckets (id, name, public, file_size_limit)
values ('print3d', 'print3d', false, 25000000)
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit;

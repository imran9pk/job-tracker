-- Job Application Tracker — initial schema
-- Run this in the Supabase SQL editor (SQL Editor -> New query).

create table if not exists public.applications (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,

    university_name text,
    job_posting_link text,
    application_portal_link text,
    city_country text,
    username text,
    password text,

    application_status text not null default 'Not Applied'
        check (application_status in ('Not Applied', 'Applied', 'Interview', 'Rejected', 'Offer')),

    deadline date,
    submission_date date,
    result_date date,
    references_submitted boolean not null default false,
    comments text,
    decision text,

    date_added timestamptz not null default now(),
    source text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists applications_user_id_idx on public.applications (user_id);
create index if not exists applications_status_idx on public.applications (application_status);

-- Keep updated_at current on every row change.
create or replace function public.set_updated_at()
returns trigger as $$
begin
    new.updated_at = now();
    return new;
end;
$$ language plpgsql;

drop trigger if exists applications_set_updated_at on public.applications;
create trigger applications_set_updated_at
    before update on public.applications
    for each row
    execute function public.set_updated_at();

-- Row Level Security: each user only sees/modifies their own rows.
alter table public.applications enable row level security;

drop policy if exists "applications_select_own" on public.applications;
create policy "applications_select_own"
    on public.applications for select
    using (auth.uid() = user_id);

drop policy if exists "applications_insert_own" on public.applications;
create policy "applications_insert_own"
    on public.applications for insert
    with check (auth.uid() = user_id);

drop policy if exists "applications_update_own" on public.applications;
create policy "applications_update_own"
    on public.applications for update
    using (auth.uid() = user_id)
    with check (auth.uid() = user_id);

drop policy if exists "applications_delete_own" on public.applications;
create policy "applications_delete_own"
    on public.applications for delete
    using (auth.uid() = user_id);

-- FoldiTrack accounts: run this once in Supabase (SQL Editor > New query > Run).
-- Each row is one folder, goal, session or settings item. People can only ever see and change their own rows.
create table if not exists public.docs (
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  col text not null check (col in ('items', 'logs')),
  id text not null check (length(id) between 1 and 200),
  data jsonb check (data is null or pg_column_size(data) < 200000),  -- null means it was deleted
  updated_at timestamptz not null default now(),
  primary key (user_id, col, id)
);
create index if not exists docs_changed on public.docs (user_id, updated_at, col, id);

-- the server's clock decides which change is newest
create or replace function public.docs_touch() returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := clock_timestamp(); return new; end $$;
drop trigger if exists docs_touch on public.docs;
create trigger docs_touch before insert or update on public.docs for each row execute function public.docs_touch();

-- a limit per person, so nobody can fill the database
create or replace function public.docs_limit() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from public.docs where user_id = (select auth.uid())) > 30000 then raise exception 'too_many_items'; end if;
  return null;
end $$;
drop trigger if exists docs_limit on public.docs;
create trigger docs_limit after insert on public.docs for each statement execute function public.docs_limit();

alter table public.docs enable row level security;
drop policy if exists "own rows" on public.docs;
create policy "own rows" on public.docs for all to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
revoke all on public.docs from anon, authenticated;
grant select, insert, update on public.docs to authenticated;

-- "Delete my account" in the app: removes the person and everything they saved
create or replace function public.delete_me() returns void language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;
revoke all on function public.delete_me() from public, anon;
grant execute on function public.delete_me() to authenticated;
revoke all on function public.docs_limit() from public, anon, authenticated;

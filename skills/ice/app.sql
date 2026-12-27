-- Who may see what, settled in the database (PostgreSQL 15 or later). Run once, as an administrator, before the app's tables.
-- The app signs in as `app`, begins a transaction for each request, calls ice.enter first and commits also what was refused;
-- a savepoint after ice.enter lets a request that fails undo its own work and keep what was counted.
create extension if not exists pgcrypto with schema public;
create role app_owner nologin;               -- owns everything; only a change of the tables runs as it
create role app login noinherit;             -- the app's: owns nothing and passes no rule by (set its password at the host)
grant execute on function public.crypt(text, text), public.gen_salt(text), public.gen_random_bytes(int) to app_owner;
create schema ice authorization app_owner;   -- the app may call a few functions here and read no table
grant app_owner to current_user;
set role app_owner;

create table ice.person (id bigint generated always as identity primary key, email text unique not null, name text not null,
  secret text not null, admin boolean not null default false);  -- secret: crypt(<password>, gen_salt('bf'))
create table ice.pass (hash bytea primary key, kind text not null check (kind in ('session', 'key', 'decoy')),
  person bigint references ice.person, made timestamptz not null default now(), ends timestamptz not null default now() + interval '12 hours',
  revoked timestamptz);                      -- a session, a program's key, or the false key that nobody uses
create table ice.used (hash bytea references ice.pass on delete cascade, origin text, last timestamptz not null default now(),
  primary key (hash, origin));               -- every address a pass came from: a stolen one comes from two
create table ice.pace (who text primary key, since timestamptz not null default now(), used int not null default 0,
  next_at timestamptz not null default now(), step interval not null default interval '2 seconds');
create table ice.notice (id bigint generated always as identity primary key, at timestamptz not null default now(),
  last timestamptz not null default now(), times int not null default 1, why text not null, origin text not null,
  sessions int not null, keys int not null, people bigint[] not null);

-- A new secret ends everything the person held: a pass taken before does not outlive it.
create function ice.end_all() returns trigger language plpgsql security definer set search_path = pg_catalog, pg_temp as $$
begin update ice.pass set revoked = now() where person = new.id and revoked is null; return null; end $$;
create trigger new_secret after update of secret on ice.person for each row when (old.secret is distinct from new.secret)
  execute function ice.end_all();

-- The amount one asker may use in a minute. Past it, the time of the next answer moves away: that time, else null.
create function ice.slow(asker text, most int) returns timestamptz language plpgsql security definer
set search_path = pg_catalog, pg_temp as $$
declare p ice.pace;
begin
  if random() < 0.001 then
    delete from ice.pace where greatest(since, next_at) < now() - interval '1 day';
    delete from ice.used where last < now() - interval '30 days';
  end if;
  insert into ice.pace (who) values (asker) on conflict (who) do nothing;
  select * into p from ice.pace where who = asker for update;
  if p.next_at > now() then return p.next_at; end if;
  if p.since < now() - interval '1 minute' then
    update ice.pace set since = now(), used = 1, step = greatest(interval '2 seconds', p.step / 2) where who = asker;
    return null;
  end if;
  if p.used >= most then
    update ice.pace set used = 0, since = now(), next_at = now() + p.step, step = least(p.step * 2, interval '1 hour')
      where who = asker returning next_at into p.next_at;
    return p.next_at;
  end if;
  update ice.pace set used = used + 1 where who = asker;
  return null;
end $$;

-- Whoever's session was used from this origin in the last 12 hours (as long as one lives) loses every session; a program's key
-- ends when it was used from there itself. The notice names all whose data was in reach from there, signed out or not. The same
-- again within the hour only counts on. `one`: this person alone.
create function ice.throw_out(reason text, from_origin text, one bigint default null) returns void language plpgsql
security definer set search_path = pg_catalog, pg_temp as $$
declare them bigint[]; s int; k int;
begin
  select coalesce(array_agg(distinct p.person order by p.person), '{}') into them from ice.pass p join ice.used u using (hash)
    where u.origin = from_origin and p.person is not null and (one is null or p.person = one)
      and u.last > now() - case p.kind when 'key' then interval '30 days' else interval '12 hours' end;
  with here as (select p.hash, p.kind, p.person from ice.pass p join ice.used u using (hash) where u.origin = from_origin
      and p.person = any (them) and p.revoked is null and p.ends > now()
      and u.last > now() - case p.kind when 'key' then interval '30 days' else interval '12 hours' end),
    gone as (update ice.pass p set revoked = now() where p.revoked is null and p.ends > now() and (p.hash in (select hash from here)
      or p.kind = 'session' and p.person in (select person from here where kind = 'session')) returning p.kind)
    select count(*) filter (where kind = 'session'), count(*) filter (where kind = 'key') into s, k from gone;
  if s + k = 0 then
    update ice.notice set times = times + 1, last = now() where id = (select max(id) from ice.notice
      where why = reason and origin = from_origin and people @> them and last > now() - interval '1 hour');
    if found then return; end if;
  end if;
  insert into ice.notice (why, origin, sessions, keys, people) values (reason, from_origin, s, k, them);
end $$;

-- The first call of a request: 'ok' (signed in or not), 'wait <time>' (answer 429) or 'out' (sign in again).
-- from_origin: the address the connection came from, never a header the asker writes.
create function ice.enter(token text, from_origin text) returns text language plpgsql security definer
set search_path = pg_catalog, pg_temp as $$
declare p ice.pass; later timestamptz; fresh boolean;
begin
  perform set_config('ice.token', '', true);
  select * into p from ice.pass where hash = sha256(convert_to(coalesce(token, ''), 'UTF8'));
  later := ice.slow('origin ' || from_origin, 60);
  if p.kind = 'decoy' then perform ice.throw_out('decoy', from_origin); return 'out'; end if;  -- also while it is slowed
  if p.revoked is null and p.ends > now() then                -- noted also while it is slowed
    insert into ice.used (hash, origin) values (p.hash, from_origin) on conflict (hash, origin) do update set last = now()
      returning xmax = 0 into fresh;
    if fresh and exists (select from ice.notice n where n.origin = from_origin and n.why = 'decoy' and n.last > p.made
      and n.last > now() - interval '12 hours') then             -- held elsewhere, now where the false key was used since;
      perform ice.throw_out('moved', from_origin, p.person); return 'out';   -- who signs in again after that goes on
    end if;
  end if;
  if later is not null then return 'wait ' || to_char(later at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'); end if;
  if coalesce(token, '') = '' then return 'ok'; end if;
  if p.hash is null or p.revoked is not null or p.ends <= now() then return 'out'; end if;
  perform set_config('ice.token', token, true);
  return 'ok';
end $$;

-- The person whose pass this request handed over, or null. Every policy asks this.
create function ice.me() returns bigint language sql stable security definer set search_path = pg_catalog, pg_temp as $$
  select person from ice.pass where hash = sha256(convert_to(current_setting('ice.token', true), 'UTF8'))
    and kind <> 'decoy' and revoked is null and ends > now() $$;

create function ice.whoami() returns table (name text, admin boolean, news int) language sql stable security definer
set search_path = pg_catalog, pg_temp as $$ select name, admin, case when admin then
  (select count(*)::int from ice.notice where last > now() - interval '1 day') end from ice.person where id = ice.me() $$;

-- The new session's token, or null: a wrong word, or too many tries for this account.
create function ice.sign_in(mail text, word text, from_origin text) returns text language plpgsql security definer
set search_path = pg_catalog, public, pg_temp as $$
declare who ice.person; token text; made text;
begin
  if ice.slow('account ' || lower(coalesce(mail, '')), 8) is not null then return null; end if;
  select * into who from ice.person where email = lower(mail);
  made := public.crypt(coalesce(word, ''), coalesce(who.secret, public.gen_salt('bf')));  -- as long for a name nobody has
  if who.id is null or made is distinct from who.secret then return null; end if;
  token := encode(public.gen_random_bytes(32), 'hex');
  insert into ice.pass (hash, kind, person) values (sha256(convert_to(token, 'UTF8')), 'session', who.id);
  insert into ice.used (hash, origin) values (sha256(convert_to(token, 'UTF8')), from_origin);
  return token;
end $$;

-- A person's own new word; it ends every session and key of theirs, this one too. False: the old word is wrong, or too many tries.
create function ice.new_word(old_word text, word text) returns boolean language plpgsql security definer
set search_path = pg_catalog, public, pg_temp as $$
declare who ice.person;
begin
  select * into who from ice.person where id = ice.me();
  if who.id is null or length(coalesce(word, '')) < 8 or ice.slow('account ' || who.email, 8) is not null
    or public.crypt(coalesce(old_word, ''), who.secret) is distinct from who.secret then return false; end if;
  update ice.person set secret = public.crypt(word, public.gen_salt('bf')) where id = who.id;
  return true;
end $$;

-- The way back for someone who forgot the word, or whose word a thief changed: an administrator gets a new one to hand over. It
-- asks for the administrator's own word, since a stolen session of theirs would otherwise open every account.
create function ice.reset_word(own_word text, mail text) returns text language plpgsql security definer
set search_path = pg_catalog, public, pg_temp as $$
declare who ice.person; made text := encode(public.gen_random_bytes(12), 'hex');
begin
  select * into who from ice.person where id = ice.me();
  if who.admin is not true or ice.slow('account ' || who.email, 8) is not null
    or public.crypt(coalesce(own_word, ''), who.secret) is distinct from who.secret then return null; end if;
  update ice.person set secret = public.crypt(made, public.gen_salt('bf')) where email = lower(mail);
  return case when found then made end;
end $$;

create function ice.sign_out() returns void language sql security definer set search_path = pg_catalog, pg_temp as $$
  update ice.pass set revoked = now() where hash = sha256(convert_to(current_setting('ice.token', true), 'UTF8')) $$;

-- What Black ICE did, for an administrator alone, the latest first: all where somebody's data was in reach, and the last 20 others.
create function ice.notices() returns table (at timestamptz, last timestamptz, times int, why text, origin text, sessions int,
  keys int, names text[], admins boolean) language sql stable security definer set search_path = pg_catalog, pg_temp as $$
  select n.at, n.last, n.times, n.why, n.origin, n.sessions, n.keys,
    array(select name from ice.person where id = any (n.people) order by id),
    exists (select from ice.person where id = any (n.people) and admin)
  from ice.notice n where (select admin from ice.person where id = ice.me()) and (n.people <> '{}'
    or n.id in (select id from ice.notice where people = '{}' order by last desc limit 20)) order by n.last desc $$;

revoke all on all functions in schema ice from public;
grant usage on schema ice to app;
grant execute on function ice.enter, ice.me, ice.whoami, ice.sign_in, ice.new_word, ice.reset_word, ice.sign_out, ice.notices to app;
reset role;

-- The false key, put as it stands beside the app's settings (its value here is an example: make your own).
--   insert into ice.pass (hash, kind, ends) values (sha256(convert_to('<the false key>', 'UTF8')), 'decoy', 'infinity');
-- Each table of the app, made as app_owner. The rule names who sees a row; `force` holds the owner to it, too.
--   create table public.booking (id bigint generated always as identity primary key,
--     person bigint not null default ice.me() references ice.person, room text not null, starts timestamptz not null);
--   alter table public.booking enable row level security;
--   alter table public.booking force row level security;
--   create policy own on public.booking to app using (person = ice.me()) with check (person = ice.me());
--   grant select, insert, delete on public.booking to app;
-- What others may know without whose it is (when a room is taken) goes through a function of its own, never a wider rule.

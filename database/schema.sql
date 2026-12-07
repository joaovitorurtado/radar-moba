-- Radar MOBA Cloud V1 - schema inicial
-- Execute no SQL Editor do projeto Supabase.
-- RLS fica habilitado; somente usuários autenticados podem ler.
-- Escritas da automação serão feitas no backend com service_role (nunca no browser).

create extension if not exists pgcrypto;

create table if not exists public.games (
    id uuid primary key default gen_random_uuid(),
    slug text not null unique,
    name text not null,
    enabled boolean not null default true,
    created_at timestamptz not null default now()
);

create table if not exists public.platforms (
    id uuid primary key default gen_random_uuid(),
    slug text not null unique,
    name text not null,
    created_at timestamptz not null default now()
);

create table if not exists public.channels (
    id uuid primary key default gen_random_uuid(),
    game_id uuid references public.games(id) on delete set null,
    platform_id uuid not null references public.platforms(id) on delete restrict,
    external_id text not null,
    name text not null,
    url text,
    metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    unique (platform_id, external_id)
);

create table if not exists public.content_items (
    id uuid primary key default gen_random_uuid(),
    game_id uuid references public.games(id) on delete set null,
    platform_id uuid not null references public.platforms(id) on delete restrict,
    channel_id uuid references public.channels(id) on delete set null,
    external_id text not null,
    title text not null,
    url text,
    content_type text not null default 'video',
    published_at timestamptz,
    metadata jsonb not null default '{}'::jsonb,
    first_seen_at timestamptz not null default now(),
    last_seen_at timestamptz not null default now(),
    unique (platform_id, external_id)
);

create table if not exists public.metric_snapshots (
    id bigint generated always as identity primary key,
    content_item_id uuid not null references public.content_items(id) on delete cascade,
    captured_at timestamptz not null default now(),
    views bigint,
    likes bigint,
    comments bigint,
    concurrent_viewers bigint,
    raw_metrics jsonb not null default '{}'::jsonb,
    unique (content_item_id, captured_at)
);

create index if not exists idx_content_items_game_published
    on public.content_items (game_id, published_at desc);
create index if not exists idx_metric_snapshots_item_captured
    on public.metric_snapshots (content_item_id, captured_at desc);
create index if not exists idx_channels_platform
    on public.channels (platform_id);

create table if not exists public.trends (
    id uuid primary key default gen_random_uuid(),
    game_id uuid references public.games(id) on delete set null,
    topic text not null,
    description text,
    evidence jsonb not null default '{}'::jsonb,
    status text not null default 'active',
    first_detected_at timestamptz not null default now(),
    last_detected_at timestamptz not null default now()
);

create table if not exists public.trend_scores (
    id bigint generated always as identity primary key,
    trend_id uuid not null references public.trends(id) on delete cascade,
    calculated_at timestamptz not null default now(),
    growth_score numeric(5,2),
    volume_score numeric(5,2),
    recurrence_score numeric(5,2),
    cross_platform_score numeric(5,2),
    opportunity_score numeric(5,2),
    radar_score numeric(5,2) not null check (radar_score between 0 and 100),
    explanation jsonb not null default '{}'::jsonb
);

create table if not exists public.ai_reports (
    id uuid primary key default gen_random_uuid(),
    report_date date not null default current_date,
    game_id uuid references public.games(id) on delete set null,
    report_type text not null,
    model text,
    content jsonb not null,
    created_at timestamptz not null default now()
);

create table if not exists public.collection_runs (
    id uuid primary key default gen_random_uuid(),
    source text not null,
    status text not null,
    started_at timestamptz not null default now(),
    finished_at timestamptz,
    records_processed integer not null default 0,
    error_message text,
    metadata jsonb not null default '{}'::jsonb
);

-- Seed idempotente
insert into public.games (slug, name) values
    ('dota-2', 'Dota 2'),
    ('deadlock', 'Deadlock'),
    ('league-of-legends', 'League of Legends')
on conflict (slug) do nothing;

insert into public.platforms (slug, name) values
    ('youtube', 'YouTube'),
    ('twitch', 'Twitch'),
    ('kick', 'Kick'),
    ('steam', 'Steam'),
    ('reddit', 'Reddit'),
    ('google-trends', 'Google Trends')
on conflict (slug) do nothing;

-- Privacidade: sem acesso anônimo. Usuários autenticados podem consultar o dashboard.
-- Desative o cadastro público em Supabase Auth e mantenha apenas sua conta.
do $$
declare
    t text;
begin
    foreach t in array array[
        'games','platforms','channels','content_items','metric_snapshots',
        'trends','trend_scores','ai_reports','collection_runs'
    ]
    loop
        execute format('alter table public.%I enable row level security', t);
        execute format('drop policy if exists "authenticated_read" on public.%I', t);
        execute format(
            'create policy "authenticated_read" on public.%I for select to authenticated using (true)',
            t
        );
    end loop;
end $$;

-- Nenhuma policy de INSERT/UPDATE/DELETE para usuários do navegador.
-- Backend com service_role executa as gravações e deve manter essa chave secreta.

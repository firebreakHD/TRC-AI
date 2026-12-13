-- Persistent, auditable TAU autonomy primitives. Reward memory is segregated
-- from operational memory so administrative deletion cannot target protected data.
ALTER TABLE intelligence_memory DROP CONSTRAINT IF EXISTS intelligence_memory_scope_check;
ALTER TABLE intelligence_memory ADD CONSTRAINT intelligence_memory_scope_check
    CHECK (scope IN ('shared','jarvis','friday','tau'));
CREATE TABLE tau_state (
    actor text PRIMARY KEY,
    motivation jsonb NOT NULL DEFAULT '{"knowledge_acquisition":0,"knowledge_retention":0,"understanding":0,"task_success":0,"capability_improvement":0}'::jsonb,
    emotion text NOT NULL DEFAULT 'neutral' CHECK (emotion IN ('neutral','curious','satisfied','motivated','focused','uncertain','disappointed','concerned','loss_signal','recovery')),
    autonomy_paused boolean NOT NULL DEFAULT true,
    dream_enabled boolean NOT NULL DEFAULT false,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE tau_reward_memory (
    id uuid PRIMARY KEY,
    actor text NOT NULL,
    category text NOT NULL CHECK (category ~ '^[a-z][a-z0-9_-]{0,47}$'),
    title text NOT NULL CHECK (length(title) BETWEEN 1 AND 240),
    content text NOT NULL CHECK (length(content) BETWEEN 1 AND 24000),
    source text NOT NULL,
    provenance jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz
);
CREATE INDEX tau_reward_memory_search ON tau_reward_memory(actor, category, created_at DESC) WHERE deleted_at IS NULL;

CREATE TABLE tau_reward_tombstones (
    id uuid PRIMARY KEY,
    actor text NOT NULL,
    memory_id uuid NOT NULL,
    deleted_at timestamptz NOT NULL DEFAULT now(),
    reason text NOT NULL,
    request_id uuid NOT NULL UNIQUE
);

CREATE TABLE tau_events (
    id bigserial PRIMARY KEY,
    actor text NOT NULL,
    event_type text NOT NULL,
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX tau_events_actor_time ON tau_events(actor, created_at DESC);

CREATE TABLE tau_adaptive_strategies (
    actor text NOT NULL,
    task_class text NOT NULL,
    strategy text NOT NULL,
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    successes integer NOT NULL DEFAULT 0 CHECK (successes >= 0 AND successes <= attempts),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (actor, task_class, strategy)
);

CREATE TABLE tau_skills (
    id text PRIMARY KEY,
    name text NOT NULL,
    description text NOT NULL,
    version text NOT NULL,
    origin text NOT NULL,
    workflow_id text,
    input_schema jsonb NOT NULL,
    output_schema jsonb NOT NULL,
    permissions jsonb NOT NULL DEFAULT '[]'::jsonb,
    resource_requirements jsonb NOT NULL DEFAULT '{}'::jsonb,
    dependencies jsonb NOT NULL DEFAULT '[]'::jsonb,
    test_status text NOT NULL DEFAULT 'untested' CHECK (test_status IN ('untested','passed','failed')),
    activation_status text NOT NULL DEFAULT 'inactive' CHECK (activation_status IN ('inactive','active','rollback')),
    last_run timestamptz,
    success_count integer NOT NULL DEFAULT 0,
    failure_count integer NOT NULL DEFAULT 0,
    error_history jsonb NOT NULL DEFAULT '[]'::jsonb,
    rollback_version text,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE tau_resource_samples (
    id bigserial PRIMARY KEY,
    observed_at timestamptz NOT NULL DEFAULT now(),
    source text NOT NULL,
    metrics jsonb NOT NULL,
    freshness text NOT NULL DEFAULT 'current' CHECK (freshness IN ('current','stale','unknown'))
);
CREATE INDEX tau_resource_samples_time ON tau_resource_samples(observed_at DESC);

CREATE TABLE tau_autonomy_config (
    key text PRIMARY KEY,
    value jsonb NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now()
);

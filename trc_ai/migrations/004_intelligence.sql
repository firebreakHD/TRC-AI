CREATE TABLE intelligence_memory (
    actor text NOT NULL,
    scope text NOT NULL CHECK (scope IN ('shared', 'jarvis', 'friday')),
    name text NOT NULL,
    value text NOT NULL,
    source text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz,
    PRIMARY KEY (actor, scope, name)
);

CREATE TABLE intelligence_observations (
    actor text NOT NULL,
    name text NOT NULL,
    value text NOT NULL,
    source text NOT NULL,
    observed_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL,
    PRIMARY KEY (actor, name)
);

CREATE TABLE intelligence_jobs (
    id uuid PRIMARY KEY,
    actor text NOT NULL,
    profile text NOT NULL CHECK (profile IN ('jarvis', 'friday')),
    state text NOT NULL DEFAULT 'queued' CHECK (state IN ('queued', 'running', 'done', 'failed', 'cancelled')),
    payload jsonb NOT NULL,
    checkpoint jsonb NOT NULL DEFAULT '{}'::jsonb,
    outcome jsonb,
    generation integer NOT NULL DEFAULT 0,
    lease_until timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL DEFAULT now() + interval '10 minutes',
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX intelligence_jobs_pending ON intelligence_jobs (created_at)
    WHERE state IN ('queued', 'running');
CREATE INDEX intelligence_jobs_actor ON intelligence_jobs (actor, updated_at DESC);

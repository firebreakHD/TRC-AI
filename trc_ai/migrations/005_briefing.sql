CREATE TABLE briefing_drafts (
    id uuid PRIMARY KEY,
    actor text NOT NULL,
    source text NOT NULL DEFAULT '',
    message_id text NOT NULL DEFAULT '',
    recipient text NOT NULL,
    subject text NOT NULL,
    body text NOT NULL,
    revision integer NOT NULL DEFAULT 1,
    state text NOT NULL DEFAULT 'draft'
        CHECK (state IN ('draft','sending','sent','rejected','uncertain','dismissed')),
    dispatch_id uuid UNIQUE,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX briefing_drafts_actor ON briefing_drafts (actor, updated_at DESC);

CREATE TABLE briefing_done_mail (
    actor text NOT NULL,
    source text NOT NULL,
    message_id text NOT NULL,
    completed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (actor, source, message_id)
);

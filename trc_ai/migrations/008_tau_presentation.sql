-- One shared TAU visual state per TRC-AI instance, visible to the Remote and
-- authenticated TRC display clients. The state contains no chat or memory text.
CREATE TABLE tau_presentation (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    session_id uuid,
    visual_state text NOT NULL DEFAULT 'standby'
        CHECK (visual_state IN ('standby','reward','receive','loss','recovery')),
    intensity smallint NOT NULL DEFAULT 0 CHECK (intensity BETWEEN 0 AND 8),
    reaction text NOT NULL DEFAULT '',
    updated_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO tau_presentation(singleton) VALUES (true)
ON CONFLICT(singleton) DO NOTHING;

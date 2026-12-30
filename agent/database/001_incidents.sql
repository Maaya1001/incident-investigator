-- What the receiver saves. Later issues add their own tables and columns in new files.

CREATE TABLE incidents (
    id serial PRIMARY KEY,
    fingerprint text NOT NULL, -- Alertmanager's own id for the alert: the same in every repeat
    alert_name text NOT NULL,
    state text NOT NULL -- the states are listed in docs/architecture/system-design.md
);

-- At most one open incident per alert. The database itself refuses a second one, even when two arrive together.
CREATE UNIQUE INDEX one_open_incident_per_alert ON incidents (fingerprint) WHERE state <> 'resolved';

CREATE TABLE jobs (
    id bigserial PRIMARY KEY,
    incident_id int NOT NULL REFERENCES incidents,
    step text NOT NULL
);

CREATE TABLE timeline_events (
    id bigserial PRIMARY KEY,
    incident_id int NOT NULL REFERENCES incidents,
    kind text NOT NULL,
    payload jsonb NOT NULL,
    at timestamptz NOT NULL DEFAULT now()
);

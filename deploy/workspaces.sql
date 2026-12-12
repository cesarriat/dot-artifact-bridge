-- Run once in a new database as a migration owner. Provision bridge_app separately.
BEGIN;
CREATE SCHEMA bridge8;
REVOKE ALL ON SCHEMA bridge8 FROM PUBLIC;
GRANT USAGE ON SCHEMA bridge8 TO bridge_app;
CREATE TABLE bridge8.members (
 tenant text, project text, actor text, permission text CHECK(permission IN ('propose','feedback','review','read','audit')),
 PRIMARY KEY(tenant,project,actor,permission)
);
CREATE TABLE bridge8.records (
 tenant text, project text, id text, seq bigint GENERATED ALWAYS AS IDENTITY,
 candidate jsonb NOT NULL, author text NOT NULL, created timestamptz DEFAULT now(),
 state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','approved','rejected')),
 reviewer text, reviewed timestamptz, publication_seq bigint,
 PRIMARY KEY(tenant,project,id), UNIQUE(tenant,project,publication_seq),
 CHECK ((publication_seq IS NOT NULL) = (state='approved')),
 CHECK (reviewer IS NULL OR reviewer <> author)
);
CREATE INDEX pending_queue ON bridge8.records(tenant,project,seq) WHERE state='pending';
CREATE TABLE bridge8.counters (tenant text, project text, n bigint NOT NULL, PRIMARY KEY(tenant,project));
CREATE TABLE bridge8.audit (
 tenant text, project text, id text, actor text NOT NULL, action text NOT NULL,
 at timestamptz DEFAULT clock_timestamp(), PRIMARY KEY(tenant,project,id,action)
);
CREATE TABLE bridge8.outbox (
 tenant text, project text, event_id text, body jsonb NOT NULL, created timestamptz DEFAULT now(),
 PRIMARY KEY(tenant,project,event_id)
);
DO $$
DECLARE t text;
BEGIN
 FOR t IN SELECT unnest(ARRAY['members','records','counters','audit','outbox']) LOOP
  EXECUTE format('ALTER TABLE bridge8.%I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE bridge8.%I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('CREATE POLICY workspace ON bridge8.%I TO bridge_app USING
    (tenant=current_setting(''bridge.tenant'',true) AND project=current_setting(''bridge.project'',true))',t);
 END LOOP;
END $$;
GRANT SELECT ON bridge8.members, bridge8.records, bridge8.audit, bridge8.counters TO bridge_app;
GRANT INSERT ON bridge8.records, bridge8.audit, bridge8.counters, bridge8.outbox TO bridge_app;
GRANT UPDATE (state,reviewer,reviewed,publication_seq) ON bridge8.records TO bridge_app;
GRANT UPDATE (n) ON bridge8.counters TO bridge_app;
COMMIT;

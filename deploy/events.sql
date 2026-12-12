-- Apply after workspaces.sql. Older outbox entries are not replayed.
BEGIN;
CREATE TABLE bridge8.subscriptions (
 tenant text, project text, sid text, actor text NOT NULL, target bytea NOT NULL,
 expires timestamptz NOT NULL, PRIMARY KEY(tenant,project,sid),
 permission text GENERATED ALWAYS AS ('read'::text) STORED,
 FOREIGN KEY(tenant,project,actor,permission) REFERENCES bridge8.members ON DELETE CASCADE
);
CREATE TABLE bridge8.deliveries (
 tenant text, project text, sid text, event_id text,
 attempts integer NOT NULL DEFAULT 0, due timestamptz DEFAULT now(),
 accepted boolean NOT NULL DEFAULT false, lease text,
 PRIMARY KEY(tenant,project,sid,event_id),
 FOREIGN KEY(tenant,project,sid) REFERENCES bridge8.subscriptions ON DELETE CASCADE,
 FOREIGN KEY(tenant,project,event_id) REFERENCES bridge8.outbox
);
CREATE INDEX dispatch_due ON bridge8.deliveries(tenant,project,due) WHERE NOT accepted AND attempts<5;
DO $$
DECLARE t text;
BEGIN
 FOREACH t IN ARRAY ARRAY['subscriptions','deliveries'] LOOP
  EXECUTE format('ALTER TABLE bridge8.%I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE bridge8.%I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('CREATE POLICY workspace ON bridge8.%I TO bridge_app USING
    (tenant=current_setting(''bridge.tenant'',true) AND project=current_setting(''bridge.project'',true))',t);
 END LOOP;
END $$;
GRANT SELECT,INSERT,UPDATE,DELETE ON bridge8.subscriptions TO bridge_app;
GRANT SELECT,INSERT,UPDATE ON bridge8.deliveries TO bridge_app;
GRANT SELECT ON bridge8.outbox TO bridge_app;
CREATE FUNCTION bridge8.enqueue() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 INSERT INTO bridge8.deliveries(tenant,project,sid,event_id)
 SELECT tenant,project,sid,NEW.event_id FROM bridge8.subscriptions
 WHERE tenant=NEW.tenant AND project=NEW.project AND expires>clock_timestamp();
 RETURN NEW;
END $$;
CREATE TRIGGER publish AFTER INSERT ON bridge8.outbox FOR EACH ROW EXECUTE FUNCTION bridge8.enqueue();
COMMIT;

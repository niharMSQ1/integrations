-- ============================================================================
-- CrowdStrike Falcon master data seed (ADDITIVE)
--
-- Every step is purely additive:
--   * No TRUNCATE, no DELETE.
--   * INSERTs use ON CONFLICT (id) DO NOTHING so the script is safe to re-run.
--   * The two linker tables (evidence_template_mappings,
--     evidence_master_collections) use NOT EXISTS guards because their
--     primary key is gen_random_uuid() instead of a fixed id.
--
-- Each numbered section is wrapped in its own BEGIN/COMMIT so a failure in
-- one block does not roll back the others.
--
-- Stable identifiers used here (referenced from app code + payloads):
--   master_tool_id        9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d
--   master_tools_domain   b8a1f2c0-2222-4a02-9a02-000000000001
--   evidence_masters      e0000002-0000-0000-0000-00000000000{1..a}
--   evidence_templates    f0000002-0000-0000-0000-00000000000{1..a}
-- ============================================================================


-- ============================================================================
-- 1) Master tools domain - Endpoint Security / EDR
-- ============================================================================
BEGIN;

INSERT INTO master_tools_domains (
  id, name, description, parent_id, created_at, updated_at
) VALUES (
  'b8a1f2c0-2222-4a02-9a02-000000000001'::uuid,
  'Endpoint Security / EDR',
  'Endpoint detection and response, threat intel and host telemetry tooling.',
  NULL,
  NOW(), NOW()
)
ON CONFLICT (id) DO NOTHING;

COMMIT;


-- ============================================================================
-- 2) CrowdStrike Falcon master tool
--    (id MUST equal the tool_id used in the /configure API payload)
-- ============================================================================
BEGIN;

INSERT INTO master_tools (
  id, status, is_active, name, image_path,
  configuration_keys, category, sync_type, scope, overview,
  permissions, resources, domain_id, created_at, updated_at
) VALUES (
  '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid,
  'active',
  true,
  'CrowdStrike Falcon',
  '/assets/integrations/crowdstrike_falcon.svg',
  '[
    {"key":"base_url","label":"Falcon API base URL","type":"url","required":true,"secret":false,"default":"https://api.crowdstrike.com"},
    {"key":"client_id","label":"Client ID","type":"string","required":true,"secret":false},
    {"key":"client_secret","label":"Client Secret","type":"string","required":true,"secret":true},
    {"key":"verify_ssl","label":"Verify SSL","type":"boolean","required":false,"secret":false,"default":true}
  ]'::json,
  'EDR',
  'pull',
  '{"read":["alerts","detections","devices","audits","prevention","quarantine","intel","policies"]}'::json,
  'CrowdStrike Falcon EDR - collects evidence for ISO 27001 (event logging, malware protection, incident management) and SOC 2 (CC6/CC7/CC8).',
  '{"required":["Hosts:read","Alerts:read","Audits:read"],"recommended":["Intel:read","Prevention Policies:read","Quarantine:read"]}'::json,
  '{"docs":"https://falcon.crowdstrike.com/documentation/page/swagger-ui-api"}'::json,
  'b8a1f2c0-2222-4a02-9a02-000000000001'::uuid,
  NOW(), NOW()
)
ON CONFLICT (id) DO NOTHING;

COMMIT;


-- ============================================================================
-- 3) Evidence catalog (evidence_masters) - 10 platform-wide entries
-- ============================================================================
BEGIN;

INSERT INTO evidence_masters (id, name, description, created_at, updated_at) VALUES
  ('e0000002-0000-0000-0000-000000000001'::uuid, 'Security Alerts and Detections',     'Falcon detection alerts (malware, behavioural, identity, exploits).',     NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000002'::uuid, 'Endpoint Device Inventory',          'Managed endpoints, sensor versions and lifecycle metadata.',              NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000003'::uuid, 'Administrative Audit Logs',          'Console / admin / role-change audit events.',                             NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000004'::uuid, 'Prevention and Block Events',        'Confirmed prevention / block actions taken by Falcon.',                   NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000005'::uuid, 'Sensor Health and Online State',     'Sensor check-in state, telemetry ingestion status.',                      NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000006'::uuid, 'Prevention Policy Snapshots',        'Prevention policy IDs and metadata (change-management evidence).',        NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000007'::uuid, 'Quarantine Records',                 'Quarantined-file actions (file hash, host, timestamp).',                  NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000008'::uuid, 'Threat Intelligence Indicators',     'Falcon Intelligence IOCs / indicators feed.',                             NOW(), NOW()),
  ('e0000002-0000-0000-0000-000000000009'::uuid, 'API Client Audit Activity',          'Audit log entries scoped to API-client actions.',                         NOW(), NOW()),
  ('e0000002-0000-0000-0000-00000000000a'::uuid, 'Endpoint Telemetry Coverage',        'Coverage indicator for telemetry streamed via FDR / Streaming API.',      NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

COMMIT;


-- ============================================================================
-- 4) CrowdStrike Falcon-specific evidence templates
--    `code` doubles as the registry key consumed by
--    services/crowdstrike_falcon/collectors/__init__.py.
--    `name` MUST match the corresponding evidence_masters.name above.
-- ============================================================================
BEGIN;

INSERT INTO evidence_master_templates (
  id, code, name, description, api_endpoint, expected_frequency, tool_id, is_active, created_at, updated_at
) VALUES
  ('f0000002-0000-0000-0000-000000000001'::uuid, 'CS_ALERTS',
   'Security Alerts and Detections',
   'Falcon detection alerts from the Alerts API (last 7 days, capped).',
   '/alerts/queries/alerts/v2', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000002'::uuid, 'CS_DEVICE_INVENTORY',
   'Endpoint Device Inventory',
   'Managed devices snapshot (Hosts API, capped 100).',
   '/devices/queries/devices/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000003'::uuid, 'CS_AUDIT_LOGS',
   'Administrative Audit Logs',
   'Falcon audit events (last 30 days, capped).',
   '/audits/queries/audit-events/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000004'::uuid, 'CS_PREVENTION_EVENTS',
   'Prevention and Block Events',
   'Detection alerts where Falcon took a prevent / block action.',
   '/alerts/queries/alerts/v2', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000005'::uuid, 'CS_SENSOR_HEALTH',
   'Sensor Health and Online State',
   'Sensor online-state distribution snapshot.',
   '/devices/queries/online-state/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000006'::uuid, 'CS_POLICY_SNAPSHOTS',
   'Prevention Policy Snapshots',
   'Prevention policy IDs and metadata.',
   '/policy/queries/prevention/v1', 'weekly',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000007'::uuid, 'CS_QUARANTINE',
   'Quarantine Records',
   'Quarantined files inventory.',
   '/quarantine/queries/quarantined-files/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000008'::uuid, 'CS_THREAT_INTEL',
   'Threat Intelligence Indicators',
   'Falcon Intelligence indicators (requires Intel:read scope).',
   '/intel/queries/indicators/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-000000000009'::uuid, 'CS_API_AUDIT',
   'API Client Audit Activity',
   'Audit events filtered to API-client activity (last 30 days).',
   '/audits/queries/audit-events/v1', 'daily',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW()),

  ('f0000002-0000-0000-0000-00000000000a'::uuid, 'CS_TELEMETRY',
   'Endpoint Telemetry Coverage',
   'Coverage indicator: managed endpoint count + Streaming API session count. Raw telemetry is delivered via FDR / SIEM, not via REST.',
   '/sensors/entities/datafeed/v2', 'weekly',
   '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid, true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

COMMIT;


-- ============================================================================
-- 5) Tool <-> template mapping (1 row per template)
--    id is gen_random_uuid(), so we guard with NOT EXISTS instead of
--    ON CONFLICT.
-- ============================================================================
BEGIN;

INSERT INTO evidence_template_mappings (id, master_tool_id, evidence_master_template_id, created_at, updated_at)
SELECT
  gen_random_uuid(),
  '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid,
  emt.id,
  NOW(), NOW()
FROM evidence_master_templates emt
WHERE emt.tool_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid
  AND NOT EXISTS (
    SELECT 1 FROM evidence_template_mappings etm
    WHERE etm.master_tool_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid
      AND etm.evidence_master_template_id = emt.id
  );

COMMIT;


-- ============================================================================
-- 6) Mark each evidence_master as collectable from the CrowdStrike Falcon tool
--    id is gen_random_uuid(), so we guard with NOT EXISTS.
-- ============================================================================
BEGIN;

INSERT INTO evidence_master_collections (
  id, evidence_master_id, evidenceable_type, evidenceable_id, evidence_from, created_at, updated_at
)
SELECT
  gen_random_uuid(),
  em.id,
  'App\Models\MasterTools',
  '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid,
  'tool',
  NOW(), NOW()
FROM evidence_masters em
WHERE em.id::text LIKE 'e0000002-%'
  AND NOT EXISTS (
    SELECT 1 FROM evidence_master_collections emc
    WHERE emc.evidence_master_id = em.id
      AND emc.evidenceable_type = 'App\Models\MasterTools'
      AND emc.evidenceable_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid
  );

COMMIT;


-- ============================================================================
-- 7) Verification (run AFTER all the inserts above)
-- ============================================================================
-- SELECT id, name, is_active, domain_id FROM master_tools
--   WHERE id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid;
-- SELECT id, name FROM master_tools_domains
--   WHERE id = 'b8a1f2c0-2222-4a02-9a02-000000000001'::uuid;
-- SELECT id, name FROM evidence_masters
--   WHERE id::text LIKE 'e0000002-%';
-- SELECT id, code, name, api_endpoint FROM evidence_master_templates
--   WHERE tool_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid;
-- SELECT id, master_tool_id, evidence_master_template_id FROM evidence_template_mappings
--   WHERE master_tool_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid;
-- SELECT id, evidence_master_id, evidence_from FROM evidence_master_collections
--   WHERE evidenceable_id = '9b7a2c4d-1e3f-4a5b-8c6d-7e8f9a0b1c2d'::uuid;

-- Seed master data for the Jenkins integration.
--
-- Idempotent: every INSERT uses ON CONFLICT DO NOTHING so the script can be
-- replayed safely. Run this once per environment BEFORE the first call to
-- POST /api/v1/integrations/jenkins/configure.

BEGIN;

-- 1) Master tool domain ------------------------------------------------------
INSERT INTO master_tools_domains (id, name, description, parent_id, created_at, updated_at)
VALUES (
  'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid,
  'DevOps / CI-CD',
  'Build, release and pipeline tooling',
  NULL,
  NOW(), NOW()
)
ON CONFLICT (id) DO NOTHING;

-- 2) Master tool: Jenkins (id MUST equal the tool_id used in the request body)
INSERT INTO master_tools (
  id, status, is_active, name, image_path,
  configuration_keys, category, sync_type, scope, overview,
  permissions, resources, domain_id, created_at, updated_at
)
VALUES (
  'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid,
  'active', true, 'Jenkins',
  '/assets/integrations/jenkins.svg',
  '[
    {"key":"base_url","label":"Jenkins URL","type":"url","required":true,"secret":false},
    {"key":"username","label":"Username","type":"string","required":true,"secret":false},
    {"key":"api_token","label":"API Token","type":"string","required":true,"secret":true},
    {"key":"verify_ssl","label":"Verify SSL","type":"boolean","required":false,"secret":false,"default":true}
  ]'::json,
  'CI-CD', 'pull',
  '{"read":["jobs","builds","plugins","nodes","credentials_meta","users"]}'::json,
  'Jenkins automation server - collects evidence for ISO 27001 and SOC 2 (access, change mgmt, logging, backup).',
  '{"required":["Overall/Read"],"recommended":["Overall/Administer"]}'::json,
  '{"docs":"https://www.jenkins.io/doc/"}'::json,
  'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid,
  NOW(), NOW()
)
ON CONFLICT (id) DO NOTHING;

-- 3) Evidence catalog (evidence_masters) -------------------------------------
-- NOTE: evidence_masters.code has been dropped on this schema, so it is NOT
-- written below. evidence_master_templates.name MUST match these names exactly
-- because evidence_provisioner.py joins them by name.
INSERT INTO evidence_masters (id, name, description, created_at, updated_at) VALUES
  ('e0000001-0000-0000-0000-000000000001'::uuid, 'System and Audit Logs',          'Jenkins controller system log and audit trail.',            NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000002'::uuid, 'Administrative Audit Trail',     'Tamper-evident log of admin actions (Audit Trail plugin).', NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000003'::uuid, 'Global Configuration & Plugins', 'config.xml and installed plugin inventory.',                NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000004'::uuid, 'User Accounts & Access Control', 'User definitions, authorization strategy and role assignments.', NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000005'::uuid, 'Installed Plugins Inventory',    'List of plugins with versions.',                            NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000006'::uuid, 'Job and Pipeline Configurations','Job/pipeline definitions and configuration history.',       NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000007'::uuid, 'Build Logs and Artifacts',       'Per-build logs, artefacts and fingerprints.',               NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000008'::uuid, 'Credentials Inventory',          'Credential IDs and scope (no secret values).',              NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000009'::uuid, 'Agent / Node Configurations',    'Configured Jenkins agents and node settings.',              NOW(), NOW()),
  ('e0000001-0000-0000-0000-00000000000a'::uuid, 'Backup and Restore Records',     'Backup schedule, last successful run and archive listing.',NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- 4) Evidence master templates (tool-specific) -------------------------------
-- `code` doubles as the registry key consumed by services/jenkins/collectors/__init__.py
INSERT INTO evidence_master_templates (
  id, code, name, description, api_endpoint, expected_frequency, tool_id, is_active, created_at, updated_at
) VALUES
  ('f0000001-0000-0000-0000-000000000001'::uuid, 'JK_SYSTEM_LOG',
   'System and Audit Logs',
   'Snapshot of Jenkins controller system log metadata.',
   '/manage/log/api/json', 'daily',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000002'::uuid, 'JK_AUDIT_TRAIL',
   'Administrative Audit Trail',
   'Audit Trail plugin events (admin actions).',
   '/audit-trail/api/json', 'daily',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000003'::uuid, 'JK_GLOBAL_CONFIG',
   'Global Configuration & Plugins',
   'Hash and key fields of config.xml and security settings.',
   '/api/json?tree=mode,nodeName,quietingDown,useSecurity,version', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000004'::uuid, 'JK_USERS_ROLES',
   'User Accounts & Access Control',
   'Users and authorization-strategy role assignments.',
   '/asynchPeople/api/json', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000005'::uuid, 'JK_PLUGIN_LIST',
   'Installed Plugins Inventory',
   'Installed plugins with versions.',
   '/pluginManager/api/json', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000006'::uuid, 'JK_JOB_CONFIGS',
   'Job and Pipeline Configurations',
   'Job/pipeline names, URLs and SCM metadata.',
   '/api/json', 'daily',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000007'::uuid, 'JK_BUILD_LOGS',
   'Build Logs and Artifacts',
   'Per-job latest build summaries (result, duration, timestamp).',
   '/api/json', 'daily',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000008'::uuid, 'JK_CREDENTIALS_LIST',
   'Credentials Inventory',
   'Credential IDs and scope only - never secret values.',
   '/credentials/store/system/domain/_/api/json', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-000000000009'::uuid, 'JK_NODE_CONFIGS',
   'Agent / Node Configurations',
   'Configured agents and online status.',
   '/computer/api/json', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW()),

  ('f0000001-0000-0000-0000-00000000000a'::uuid, 'JK_BACKUP_RECORDS',
   'Backup and Restore Records',
   'ThinBackup plugin status and recent backup listing.',
   '/thinBackup/api/json', 'weekly',
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- 5) Tool <-> template mapping ------------------------------------------------
INSERT INTO evidence_template_mappings (id, master_tool_id, evidence_master_template_id, created_at, updated_at)
SELECT
  gen_random_uuid(),
  'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid,
  emt.id,
  NOW(), NOW()
FROM evidence_master_templates emt
WHERE emt.tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid
  AND NOT EXISTS (
    SELECT 1 FROM evidence_template_mappings etm
    WHERE etm.master_tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid
      AND etm.evidence_master_template_id = emt.id
  );

-- 6) evidence_master_controls (template -> controls) --------------------------
-- PENDING: fill in once we know the controls.short_name convention used in
-- this DB (e.g. is it `A.12.4.1` / `CC6.1`, or `ISO27001-A.12.4.1`, etc.).
-- Mapping reference: documentations/jenkins.md sec. "Artifact-to-Control Mapping Table".
--
-- WITH mappings(template_code, control_short_name) AS (
--   VALUES
--     ('JK_SYSTEM_LOG',       '<short_name>'),
--     ('JK_AUDIT_TRAIL',      '<short_name>')
--     -- ...
-- )
-- INSERT INTO evidence_master_controls (control_id, evidence_master_template_id, created_at, updated_at)
-- SELECT c.id, emt.id, NOW(), NOW()
-- FROM mappings m
-- JOIN evidence_master_templates emt ON emt.code = m.template_code
-- JOIN controls c ON c.short_name = m.control_short_name
-- ON CONFLICT (control_id, evidence_master_template_id) DO NOTHING;

COMMIT;

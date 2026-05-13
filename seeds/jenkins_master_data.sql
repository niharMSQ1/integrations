BEGIN;

DELETE FROM master_tools_domains
WHERE id = 'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid;

INSERT INTO master_tools_domains (
  id, name, description, parent_id, created_at, updated_at
) VALUES (
  'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid,
  'DevOps / CI-CD',
  'Build, release and pipeline tooling',
  NULL,
  NOW(), NOW()
);

COMMIT;


-- ============================================================================
-- 2) Jenkins master tool (id MUST equal the tool_id used in the API payload)
-- ============================================================================
BEGIN;

DELETE FROM master_tools
WHERE id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;

INSERT INTO master_tools (
  id, status, is_active, name, image_path,
  configuration_keys, category, sync_type, scope, overview,
  permissions, resources, domain_id, created_at, updated_at
) VALUES (
  'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid,
  'active',
  true,
  'Jenkins',
  '/assets/integrations/jenkins.svg',
  '[
    {"key":"base_url","label":"Jenkins URL","type":"url","required":true,"secret":false},
    {"key":"username","label":"Username","type":"string","required":true,"secret":false},
    {"key":"api_token","label":"API Token","type":"string","required":true,"secret":true},
    {"key":"verify_ssl","label":"Verify SSL","type":"boolean","required":false,"secret":false,"default":true}
  ]'::json,
  'CI-CD',
  'pull',
  '{"read":["jobs","builds","plugins","nodes","credentials_meta","users"]}'::json,
  'Jenkins automation server - collects evidence for ISO 27001 and SOC 2 (access, change mgmt, logging, backup).',
  '{"required":["Overall/Read"],"recommended":["Overall/Administer"]}'::json,
  '{"docs":"https://www.jenkins.io/doc/"}'::json,
  'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid,
  NOW(), NOW()
);

COMMIT;


-- ============================================================================
-- 3) Evidence catalog (evidence_masters) - 10 platform-wide entries
-- ============================================================================
BEGIN;

DELETE FROM evidence_masters WHERE id IN (
    'e0000001-0000-0000-0000-000000000001'::uuid,
    'e0000001-0000-0000-0000-000000000002'::uuid,
    'e0000001-0000-0000-0000-000000000003'::uuid,
    'e0000001-0000-0000-0000-000000000004'::uuid,
    'e0000001-0000-0000-0000-000000000005'::uuid,
    'e0000001-0000-0000-0000-000000000006'::uuid,
    'e0000001-0000-0000-0000-000000000007'::uuid,
    'e0000001-0000-0000-0000-000000000008'::uuid,
    'e0000001-0000-0000-0000-000000000009'::uuid,
    'e0000001-0000-0000-0000-00000000000a'::uuid
);

INSERT INTO evidence_masters (id, name, description, created_at, updated_at) VALUES
  ('e0000001-0000-0000-0000-000000000001'::uuid, 'System and Audit Logs',           'Jenkins controller system log and audit trail.',                  NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000002'::uuid, 'Administrative Audit Trail',      'Tamper-evident log of admin actions (Audit Trail plugin).',       NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000003'::uuid, 'Global Configuration & Plugins',  'config.xml and installed plugin inventory.',                      NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000004'::uuid, 'User Accounts & Access Control',  'User definitions, authorization strategy and role assignments.',  NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000005'::uuid, 'Installed Plugins Inventory',     'List of plugins with versions.',                                  NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000006'::uuid, 'Job and Pipeline Configurations', 'Job/pipeline definitions and configuration history.',             NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000007'::uuid, 'Build Logs and Artifacts',        'Per-build logs, artefacts and fingerprints.',                     NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000008'::uuid, 'Credentials Inventory',           'Credential IDs and scope (no secret values).',                    NOW(), NOW()),
  ('e0000001-0000-0000-0000-000000000009'::uuid, 'Agent / Node Configurations',     'Configured Jenkins agents and node settings.',                    NOW(), NOW()),
  ('e0000001-0000-0000-0000-00000000000a'::uuid, 'Backup and Restore Records',      'Backup schedule, last successful run and archive listing.',      NOW(), NOW());

COMMIT;


-- ============================================================================
-- 4) Jenkins-specific evidence templates
--    `code` doubles as the registry key consumed by
--    services/jenkins/collectors/__init__.py.
--    `name` MUST match the corresponding evidence_masters.name above.
-- ============================================================================
BEGIN;

DELETE FROM evidence_master_templates
WHERE tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid
   OR id IN (
     'f0000001-0000-0000-0000-000000000001'::uuid,
     'f0000001-0000-0000-0000-000000000002'::uuid,
     'f0000001-0000-0000-0000-000000000003'::uuid,
     'f0000001-0000-0000-0000-000000000004'::uuid,
     'f0000001-0000-0000-0000-000000000005'::uuid,
     'f0000001-0000-0000-0000-000000000006'::uuid,
     'f0000001-0000-0000-0000-000000000007'::uuid,
     'f0000001-0000-0000-0000-000000000008'::uuid,
     'f0000001-0000-0000-0000-000000000009'::uuid,
     'f0000001-0000-0000-0000-00000000000a'::uuid
   );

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
   '/api/json', 'weekly',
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
   'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid, true, NOW(), NOW());

COMMIT;


-- ============================================================================
-- 5) Tool <-> template mapping (1 row per template)
-- ============================================================================
BEGIN;

DELETE FROM evidence_template_mappings
WHERE master_tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;

INSERT INTO evidence_template_mappings (id, master_tool_id, evidence_master_template_id, created_at, updated_at)
SELECT
  gen_random_uuid(),
  'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid,
  emt.id,
  NOW(), NOW()
FROM evidence_master_templates emt
WHERE emt.tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;

COMMIT;


-- ============================================================================
-- 6) Verification (run AFTER all the inserts above)
-- ============================================================================
-- SELECT id, name, is_active, domain_id FROM master_tools
--   WHERE id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;
-- SELECT id, name FROM master_tools_domains
--   WHERE id = 'b8a1f2c0-1111-4a01-9a01-000000000001'::uuid;
-- SELECT id, name FROM evidence_masters
--   WHERE id::text LIKE 'e0000001-%';
-- SELECT id, code, name, api_endpoint FROM evidence_master_templates
--   WHERE tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;
-- SELECT id, master_tool_id, evidence_master_template_id FROM evidence_template_mappings
--   WHERE master_tool_id = 'd270e67f-878d-4667-8d59-599b0e4ce93c'::uuid;

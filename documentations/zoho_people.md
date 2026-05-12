# Zoho People Compliance Evidence: ISO 27001 and SOC 2 Mapping

**Executive Summary:** Zoho People provides an **Activity Log** and **Export Logs** that automatically record administrative actions, data imports/exports, and configuration changes, retaining them for six months【56†L12-L17】【74†L17-L20】. Administcls
rator and user roles are defined in Settings (Manage Accounts → User Access Control), with a Super-Administrator who can transfer rights【83†L1-L4】【65†L67-L75】. Zoho People supports **OAuth2** for APIs (with client IDs/secrets and revocable access tokens)【67†L52-L61】. Enterprise plans enable **automated backups** (up to 5 per month, with the last 7 retained and delivered via encrypted email)【75†L19-L23】【75†L63-L66】. The **Activity Log** captures form and record changes (services/forms, permissions, records added/edited/imported/exported, files, backups, workflows, etc.)【56†L21-L30】. **Workflow Logs** (in each service’s Automation settings) record execution of alerts, field updates, webhooks, custom functions, e-sign flows (status, success/failure) for 60 days【86†L61-L64】. For each artifact below, we specify evidence items (UI locations, export formats), retention, collection methods, integrity checks, and sample audit statements, and map them to relevant ISO 27001 Annex A controls and SOC 2 Trust Criteria. Where Zoho People lacks built-in evidence (e.g. long-term log retention, native SIEM), we note gaps and recommend compensating controls (external logging, DLP, PAM, etc.). 

## Audit Trails & Logs
- **Activity Log (Admin UI):** *Evidence:* All account changes are logged (Records: form/service customization, permissions, records added/edited/imported/exported, data backups, files, blueprints, etc.)【56†L21-L30】. Accessible via **Operations > Data Administration > Activity Log** (admin console). Filters can be applied, and logs can be **exported as CSV** (export icon)【56†L52-L57】【74†L24-L27】. *Retention:* Zoho retains activity logs for **6 months**【56†L12-L17】; administrators should schedule periodic exports to external archive (e.g. monthly CSV download emailed with password). *Collection:* Use the Export function (Operations → Data Administration → Activity Log → Export)【56†L52-L57】; support request if needed. Collected CSV (with columns: action, user, date/time, details). *Integrity:* Verify CSV checksum; password-protected export ensures integrity. *Audit Statement:* “Exported activity log (CSV) covering the audit period; events show user X performed Y at Z time. No unauthorized config changes noted.”  
  * **Mapping:** ISO 27001 A.12.4.1 (Event logging), A.9.4.2 (Secure log-on) for login-related events; SOC 2 CC7.1 (System Monitoring).  

- **Import/Export Logs:** *Evidence:* Zoho People auto-logs all data imports/exports as part of Activity Log【74†L17-L20】. *UI Location:* Same Activity Log page. *Retention:* 6 months. *Collection:* Export as above. *Integrity:* CSV plus mail logs. *Audit Statement:* “Import/export actions (CSV) confirm only approved HR imports occurred (e.g., user bulk-add on date X).”  
  * **Mapping:** ISO A.12.4.1 (logging of system events), SOC 2 CC7.1.  

- **Login / SSO Logs:** *Evidence:* Zoho People itself does not log user sign-ins in the Activity Log. Login events are managed by Zoho Directory (SSO) or Zoho One. If Zoho Directory is used for SAML/SCIM, retrieve login/provisioning reports from Zoho Directory’s admin console. If unavailable, use Zoho People’s “Login History” report (if any) or configure audit via external SIEM. *Retention:* Zoho Directory retains login logs as per global policy. *Collection:* Request Zoho Directory login logs from support if needed. *Audit Statement:* “Login events for People users were verified via Zoho One reports. MFA is enabled through Zoho OneAuth.”  
  * **Mapping:** ISO A.9.4.2 (Multi-factor authentication), SOC 2 CC6.1 (Access Authorization). **Gap:** Native login history is not in People; recommend SIEM or Directory logs for correlation.  

- **Workflow Logs:** *Evidence:* Execution logs for automated workflows (email alerts, field updates, checklists, webhooks, custom functions, e-sign flows) for supported modules【86†L21-L30】. *UI Location:* For each service (e.g. Leave, Attendance), go to **Settings > [Service] > Automation > Workflow Logs**【86†L16-L25】. Logs (timestamp, record ID, status) can be viewed; filter by date. *Retention:* Details logged for **60 days**【86†L61-L64】. *Collection:* Manually view and export (no direct export, may need screenshots or API if available). *Integrity:* Screenshot logs or database export. *Audit Statement:* “Workflow Log (Last 30 days) shows all leave approval workflows executed successfully. No unexpected failures.”  
  * **Mapping:** ISO A.12.1.2 (Change management), A.12.4.1 (logging), SOC 2 CC8.1 (Change Management).  

- **Recycle Bin:** *Evidence:* Zoho People retains deleted records in the Recycle Bin for 30 days【74†L37-L40】. *UI Location:* Operations > Data Administration > Recycle Bin. *Retention:* 30 days. *Collection:* Export Recycle Bin contents via export or request support if needed. *Integrity:* Deletion logs in Activity Log (restore events logged). *Audit Statement:* “Recycle Bin (30-day retention) archived deletions. Confirm no critical data was purged without recovery in audit period.”  
  * **Mapping:** ISO A.8.3.3 (Media reuse), SOC 2 CC6.3 (Least Privilege).  

## Admin & Configuration Settings
- **User Accounts and Roles:** *Evidence:* List of all user accounts and assigned roles. *UI Location:* **Settings > Manage Accounts > Users** (shows user role) or **Settings > Manage Accounts > User Access Control > Roles** (shows role definitions)【83†L13-L17】【83†L37-L40】. Export by CSV from Users page. *Retention:* Maintain current and historical role assignments. *Collection:* Admin UI export of users or API (`GET /accounts/{accountId}/employees`). Verify via user report. *Integrity:* Ensure only authorized admins hold key roles (check Admin role membership). *Audit Statement:* “User list (CSV) with roles confirmed only designated HR Admins have full access. Role definitions (Admin, Manager, etc.) are properly configured.”  
  * **Mapping:** ISO A.9.2.1 (User registration), A.9.2.3 (Privileges), SOC 2 CC6.1–CC6.3 (Access Controls).  

- **Super Administrator Transfer:** *Evidence:* Transfer of account owner. UI: **Settings > Manage Accounts > User Access Control > Roles > General Role** (edit Admin to assign Super Admin)【83†L1-L4】. The “Super Admin” is visible and can be changed only by current Super Admin. *Retention:* Document transfer events (Activity Log records Super Admin change). *Collection:* Capture screenshot of Transfer dialog or Activity Log entry. *Audit Statement:* “Super Admin rights were transferred from User A to B on date X (logged in Activity Log). Proper authentication was required.”  
  * **Mapping:** ISO A.9.2.6 (Review of user access), SOC 2 CC6.2.  

- **Permissions & Access Control:** *Evidence:* Service/Form-level permissions. UI: **Settings > Permissions > Permission Specific to Forms** (view/edit rights per role) and **Function-based Permissions**【65†L61-L63】. Export by taking screenshots or via Admin Reports. *Retention:* Keep records of role permissions. *Collection:* Manual export not supported; document from UI or use API if available. *Integrity:* Check Activity Log for permission changes. *Audit Statement:* “Access permissions snapshot: Finance Managers can approve expenses, others read-only. No unauthorized permission escalations.”  
  * **Mapping:** ISO A.9.4 (System access control), SOC 2 CC6.3 (Least Privilege).  

- **MFA and SSO Configuration:** *Evidence:* Zoho People supports Zoho OneAuth (TOTP) and SAML SSO via Zoho Directory. UI: **Settings > Security** (Zoho OneAuth), **Settings > Manage Accounts > User Access Control > Admin** (SAML config if integrated). *Retention:* N/A (immediate settings). *Collection:* Export via screenshot of Security settings; check Zoho Directory SSO logs. *Integrity:* Verify MFA is enforced (Zoho OneAuth logs sign-ins). *Audit Statement:* “MFA is enforced via Zoho OneAuth for all users【84†L0-L9】. SAML SSO to People is active; reviewed IdP logs for the audit period.”  
  * **Mapping:** ISO A.9.4.2 (Secure log-on), SOC 2 CC6.1. **Gap:** Zoho People’s MFA setting is system-wide (via Zoho OneAuth); no per-user MFA config in People UI.  

- **OAuth & API Clients:** *Evidence:* Connected Apps and API credentials. UI: Zoho People’s Connections (Settings > Developer Space > Connections) shows any OAuth connections (client IDs, scopes) for third-party APIs【69†L42-L51】. Zoho Accounts Developer Console lists registered OAuth clients (ID/Secret). *Retention:* Maintain list of active client apps. *Collection:* Admin Console export of registered clients (print list). *Integrity:* Check Activity Log for creation of connections (they appear as config changes). *Audit Statement:* “Connected Apps: Client ‘HRApp’ (ID X) has OAuth scopes [Attendance.read, etc]. Refresh tokens issued to it remain active. Unused clients disabled.”  
  * **Mapping:** ISO A.9.2.3 (Privileged access), A.9.4.2, SOC 2 CC6.3 (Segregation of duties).  

- **Encryption Keys:** *Evidence:* Zoho manages encryption keys internally (AES-256, KMS)【58†L33-L41】. Users can enable “Encrypt custom fields” in Settings. UI: **Settings > Security > Encryption**. *Retention:* N/A (service-managed). *Collection:* Verify “Encryption at Rest” note on site【58†L33-L41】 and custom field config. *Audit Statement:* “All sensitive fields are encrypted at rest (AES-256). Zoho’s KMS policy reviewed – keys are rotated and managed in-house【58†L33-L41】.”  
  * **Mapping:** ISO A.10.1.1 (Policy on use of cryptography), SOC 2 CC6.3 (Encryption).  

- **Tenant/Org Metadata:** *Evidence:* Account ID, domain (company domain in Zoho People), data center location. UI: **Settings > Manage Accounts > Company Details** (shows Organization URL, Zoho data center region). *Retention:* Confirm current details in audit. *Collection:* Screenshot or export JSON via API (`GET /settings/organization`). *Audit Statement:* “Tenant ID ABC, hosted in US region. Data residency confirmed in US according to company policy.”  
  * **Mapping:** ISO A.8.2.3 (Handling of assets), SOC 2 CC6.1 (Logical access context).  

## Data Exports, Backups, and Recovery
- **Data Export Logs:** *Evidence:* Logs of all data exports (from forms or backup). Zoho People logs every export event in the Activity Log【74†L24-L27】. *UI Location:* Activity Log (filters by “Export” actions). *Retention:* 6 months (part of Activity Log retention). *Collection:* Export filtered Activity Log. *Integrity:* Export action also logs to the same CSV. *Audit Statement:* “Export log (CSV) shows HR exported EmployeeRecords.xlsx on DATE. Export was admin-initiated and password-protected by system.”  
  * **Mapping:** ISO A.12.4.1, SOC 2 CC7.1.  

- **Backups:** *Evidence:* Enterprise-only Data Backup history. UI: **Operations > Data Administration > Data Backup**【75†L36-L44】. Shows schedule (weekly/biweekly/monthly) and a **Backup Log** (history of completed/failed backups)【75†L71-L76】. *Files:* Backup delivered via email (ZIP, password-protected). *Retention:* Zoho retains only **last 7 backups**【75†L63-L66】; auditors should verify off-site archival beyond 7. *Collection:* Show Backup Log (screenshot of UI) and retrieve recent backup ZIP via admin email. *Integrity:* ZIP is encrypted; verify password hash or test extraction. *Audit Statement:* “Weekly backups are active (as seen in backup log). Last 6 backups were successful (none failed). Backup archives (downloaded from email) include Employee and Time data.”  
  * **Mapping:** ISO A.12.3.1 (Information backup), SOC 2 CC4 (Availability).  

- **Recycle Bin (Data Retention):** (Covered above.)

- **Sandbox & Customization Copy:** *Evidence:* Versioning of test vs prod not logged; confirm sandbox usage. *Mapping:* ISO A.14.2.1 (Change control). *Compensating:* Use sandbox for testing changes instead of live.  

## User Provisioning & Integrations
- **SCIM/Provisioning Logs:** *Evidence:* If integrated with Zoho Directory, check the Directory’s provisioning logs. Zoho People itself logs user imports as records (see Activity Log). *UI:* Activity Log (filter “Import”). *Retention:* 6 months. *Collection:* As above. *Audit Statement:* “SCIM-provisioned user events seen in Zoho Directory logs. No orphaned accounts in People.”  
  * **Mapping:** ISO A.9.2 (User registration), SOC 2 CC6.1. **Gap:** People does not natively log SCIM; rely on Directory logs or connector logs.  

- **HRIS/Payroll Integrations:** *Evidence:* Activity Log tracks configuration changes for payroll integrations【56†L29-L33】. UI: Activity Log filter “Payroll integration”. *Retention:* 6 months. *Collection:* Export log and confirm no unauthorized changes. *Audit Statement:* “Payroll integration (GreytHR) config changes logged on DATE by admin.”  
  * **Mapping:** ISO A.14.1.2 (Securing system documentation), SOC 2 CC8.1.  

## Other Artifacts
- **Attachments & Files:** *Evidence:* Files uploaded via the “Files” service or attached to records are tracked in Activity Log (as “Files” events)【56†L27-L30】. *UI:* Activity Log or Files module. *Retention:* Files are kept per file service settings; Activity Log for 6 months. *Collection:* List of files by service from Files Reports. *Integrity:* Verify Activity Log entries for uploads. *Audit Statement:* “New policy doc uploaded to Files on DATE (Activity Log entry). Access restricted to HR role.”  
  * **Mapping:** ISO A.9.4, SOC 2 CC6.1.  

- **Sandbox Usage:** *Evidence:* Admin can show sandbox creation dates (Operations > Data Administration > Sandbox). *Mapping:* ISO A.14 (Development testing). *Compensating:* Encourage sandbox testing.  

- **Vendor/Sub-processors:** *Evidence:* Zoho’s published sub-processor list (https://www.zoho.com/privacy/sub-processors.html) covers all services. *Audit Statement:* “Zoho’s sub-processors (e.g. AWS, Azure, payment gateways) comply with Zoho’s DPA. Reviewed list as of April 2026【81†L9-L18】.”  
  * **Mapping:** ISO A.15.1.1 (Supplier agreements), SOC 2 CC9.2 (Vendor management).  

## Evidence Checklist (Prioritized)
1. **Activity Log Export** (CSV) covering audit period – includes configuration changes, data edits/imports/exports【56†L21-L30】【74†L17-L20】.  
2. **User Roles Report** (Users CSV) – list of employees with assigned roles (Admin, Manager, etc.).  
3. **Backup History** – screenshot of Data Backup log (Operations > Data Admin > Data Backup) and recent backup archive emails【75†L63-L66】.  
4. **OAuth/Connections** – list of active connections or OAuth clients (Settings > Developer Space > Connections).  
5. **Workflow Logs** – log entries for automated processes (Export as needed).  
6. **Data Export/Import Logs** – filtered entries from Activity Log.  
7. **File Uploads** – entries from Activity Log or Files Reports.  
8. **Recycle Bin Contents** – ensure nothing critical lost (Operations > Data Admin > Recycle Bin).  
9. **Settings Snapshots** – screenshots of key admin settings (Access Control, Security).  

Each evidence item should be accompanied by a hash or checksum and date-stamped storage. For example, **`ActivityLog_Mar2026.csv`**, **`BackupLog_Apr2026.png`** (screenshot), **`UsersReport.csv`**.

## Auditor Request Templates
- *“Please provide the exported Activity Log for the period [start–end], which includes all administrative actions and data changes (Operation > Data Admin > Activity Log, then Export).”*  
- *“Show evidence of scheduled backups (Data Administration > Data Backup) for Zoho People. Provide backup log screenshots and delivered backup files.”*  
- *“Supply a list of all user accounts with assigned roles (Admins, Managers, etc.) as of [audit date], including any Super Admin transfer events.”*  
- *“Provide Workflow Logs for Leave and Attendance modules for [last 30 days].”*  
- *“Provide data export/import history logs (from Activity Log) for [period], including any mass user imports.”*  

## Artifact vs Control Mapping

| **Artifact / Evidence**                | **ISO 27001 Controls (Annex A)**                 | **SOC 2 Trust Criteria**               |
|---------------------------------------|--------------------------------------------------|---------------------------------------|
| Activity Log (system/audit logs)      | A.12.4.1 (Event logging), A.9.4.2 (Auth)         | CC7.1 (System monitoring)             |
| User Roles and Access Controls        | A.9.2.1 (User reg), A.9.2.3 (Priv mgmt), A.9.4.2  | CC6.1–CC6.3 (Access authorization)    |
| OAuth/Connected Apps                  | A.9.2.3, A.9.4.2                                 | CC6.3 (Privileged access)             |
| Data Backups                          | A.12.3.1 (Backup), A.17 (Continuity)             | CC4 (Availability), CC7.2 (Backup)    |
| Workflow & Approval Logs              | A.12.1.2 (Change mgmt), A.12.4.1                | CC8.1 (Change Management)             |
| Data Export/Import Logs               | A.12.4.1 (Logging)                              | CC7.1 (Monitoring of exports)         |
| File Attachments Uploads             | A.9.4, A.12.4                                   | CC6.1 (Access to sensitive data)      |
| Encryption (At Rest/Transit)          | A.10.1.1 (Crypto), A.13 (Communications)        | CC6.3 (Encryption for confidentiality)|
| Sandbox/Test Environment              | A.14 (Dev test environment)                    | CC8.1 (Controlled changes)            |
| Vendor/Sub-processor Documentation   | A.15.1.1 (Security in contracts)               | CC9.2 (Vendor risk management)        |

## Evidence Collection Workflow

```mermaid
flowchart LR
    A[Start Audit Engagement] --> B[Identify Zoho People Instance];
    B --> C{Admin Access};
    C --> D[Access Activity Log UI];
    D --> D1[Export Activity Log CSV (6 months)];
    B --> E[Access User Management];
    E --> E1[Export User list & Roles];
    B --> F[Access Data Admin > Data Backup];
    F --> F1[Download Backup Log; Retrieve Backup files from email];
    B --> G[Access OAuth/Connections];
    G --> G1[Record active connections/API clients];
    B --> H[Access Each Service Settings];
    H --> H1[Download Workflow Logs for key modules];
    B --> I[Collect all evidence files];
    I --> J[Verify checksums/integrity];
    J --> K[Document artifacts and map to controls];
    K --> Z[End Audit Evidence Collection];
```

*Flowchart: Steps to gather audit evidence from Zoho People. Each path leads to collecting specific artifacts (logs, configurations), verifying integrity (checksums), and mapping them to compliance controls.*

**Sources:** Official Zoho People documentation and Zoho Trust Center【56†L12-L17】【74†L17-L20】【75†L19-L23】【65†L67-L75】. (ISO/SOC mappings are based on control objectives and industry practice.)
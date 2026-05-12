# Evidence Collection from Jenkins for ISO 27001 & SOC 2 Compliance

## Executive Summary

This report provides a comprehensive, actionable mapping of Jenkins artifacts to ISO 27001 (Annex A) controls and SOC 2 Trust Services Criteria. We inventory Jenkins features (security realms, authorization strategies, pipeline-as-code, etc.), configuration and plugin data, logs, build records, credentials and secrets, node/agent definitions, and backup archives. For each evidence type we specify exact items (files, UI pages, logs), typical paths or locations, retention guidance, collection methods (API/CLI/filesystem), integrity checks, and sample audit statements. Each artifact is explicitly mapped to relevant ISO 27001 Annex A controls and SOC 2 criteria (e.g. logical access, change management, logging). Where Jenkins lacks native evidence (e.g. immutable audit logs, built-in MFA enforcement), we note gaps and recommend compensating controls (third-party tools, processes, or policies). We conclude with a prioritized checklist of evidence items, sample evidence filenames/outputs, auditor-request templates, an artifact-vs.-control mapping table, and a Mermaid flowchart of the evidence-collection process. All guidance is drawn from official Jenkins documentation and plugin docs (with Jenkins’ own docs cited for specifics).

---

# Jenkins Artifacts and Security-Relevant Data

## System Logs and Audit Trails

### Evidence Items

Jenkins generates logs both on the host and inside the UI. By default, system logs on Linux come from systemd (`journalctl -u jenkins`), on Windows from `%JENKINS_HOME%/jenkins.out` and `.err`, and on macOS in `/var/log/jenkins/jenkins.log`.
The Jenkins web UI offers **Manage Jenkins → System Log** page and custom Log Recorders; these can be configured to capture security-relevant events (login attempts, permission changes, etc.).
An Audit Trail plugin (if installed) writes a tamper-evident log of administrative actions. For example, the Audit Trail Plugin adds a “Log file” configuration (showing e.g. `/var/log/jenkins/audit-%g.log`) and records who performed job/view create/delete, credential usage, script console runs, etc.

### Figure

**Figure:** Audit Trail plugin file logger configuration (**Manage Jenkins → Audit Trail**) captures who ran each significant action.

### UI/Path

* **Manage Jenkins → “System Log”** (for viewing)
* Filesystem logs at `${JENKINS_HOME}/jenkins.log` or `%JENKINS_HOME%/jenkins.out/err`
* Audit Trail plugin settings under **Manage Jenkins**

### Retention

Retain system and audit logs for the full audit period (typically ≥12 months) to meet SOC 2 and ISO requirements. Configure log rotation (e.g. systemd or plugin settings) to preserve ≥1 year.

### Collection

Export logs via Jenkins CLI (`get-system-log`), SSH/SCP from the server, or via the API/Support Core plugin to file.
For Audit Trail, fetch the log files from disk or Syslog as configured.

### Integrity

Hash or digitally sign log files (e.g. SHA256) after collection; Jenkins logs can be archived in WORM storage. Enable file-permissions so only root/Jenkins user can write.

### Sample Audit Statement

> “The jenkins.log from the Jenkins controller (path `/var/log/jenkins/jenkins.log`) shows all startup/shutdown and system events. It is retained for 18 months (rotated daily, 30-day log count) and checksums are verified monthly.”

---

# Global Configuration and Plugin Metadata

## Evidence Items

The core Jenkins configuration (`$JENKINS_HOME/config.xml`) captures security settings (security realm, authorization strategy, CSRF, agent protocols, etc.).
Additional files in `$JENKINS_HOME/*.xml` include main config and Jenkins version info.
Installed plugins (their names and versions) are evident in the `$JENKINS_HOME/plugins/` directory as `.hpi/.jpi` files and listed on **Manage Jenkins → Plugin Manager**. Jenkins’ ThinBackup plugin and official backup guide recommend backing up all plugins (`plugins/*.hpi`, `plugins/*.jpi`).
Plugins matter for controls like vulnerability management (ISO A.14.2.5) and availability (compatible versions).

## UI/Path

* `$JENKINS_HOME/config.xml` (global config) and any `<JOB>.xml` under `$JENKINS_HOME/jobs/…`
* `$JENKINS_HOME/plugins/` directory (each plugin’s `.hpi/.jpi`)
* **Manage Jenkins → Plugin Manager** (Installed tab) shows plugin list
* Jenkins CLI `list-plugins`

### Retention

Keep backup copies of all `.xml` configs and plugin binaries matching the audited environment. Retain installation manifests (e.g. plugin list with version) for historical evidence (≥ audit period).

### Collection

Copy `config.xml`, `credentials.xml`, and all `$JENKINS_HOME/*.xml` and `$JENKINS_HOME/plugins/` contents. Use `jenkins-cli list-plugins` or the Plugin Manager UI as supplemental evidence of versions. The Configuration as Code plugin (if used) can export YAML of entire config.

### Integrity

Verify checksums for config backups; ensure plugin jars match source by signature. Example: run `sha256sum` on `$JENKINS_HOME/config.xml` and store digest.

### Sample Audit Statement

> “The global Jenkins config (`config.xml`) and plugin inventory were collected. The plugin directory contains versioned `.hpi` files for all components, and we confirmed their checksums. The collected `config.xml` (hash XYZ) shows Role-Based Authorization is enabled (users/groups defined) – satisfying access control requirements.”

---

# User Accounts and Access Controls

## Evidence Items

Jenkins user definitions and permissions (matrix or role-based) are stored in `$JENKINS_HOME/users/` (one subdirectory per user containing `config.xml`) and/or `$JENKINS_HOME/credentials.xml` (for stored credentials).
The chosen authorization strategy (e.g. Matrix Authorization Strategy, Role Strategy) is set in `config.xml` or via **Manage Jenkins → Configure Global Security**. For example, the Matrix strategy’s “Overall/Administer” grants full control.
Audit evidence includes:

* A snapshot of **Manage Jenkins → Configure Global Security**
* Exports of user/role assignments

If SSO (SAML/LDAP) is used, configuration settings and IDP logs are relevant. Jenkins API tokens (found in user config) should be reviewed.

## UI/Path

* **Manage Jenkins → Configure Global Security** (security realm and authorization)
* `$JENKINS_HOME/users/` (local accounts)
* `$JENKINS_HOME/authorizationStrategy.xml` or embedded in `config.xml`

### Retention

Documentation/policies for access (e.g. who is admin) should be recorded quarterly (see ISO A.9.2.6). Store exported user-role lists each audit.

### Collection

Export user lists via CLI (`list-users`) or copy `$JENKINS_HOME/users/*/config.xml`. Screenshot or print the Manage Jenkins security page. Ensure to record roles (e.g. Admin, Read, etc.) with user IDs.

### Integrity

Secured access (only admins have `Overall/Administer`). For evidence, note who has admin rights.

### Sample Audit Statement

> “We collected the access control settings from Jenkins: the `securityRealm` and `authorizationStrategy` sections of `config.xml` show LDAP authentication with Matrix-based roles. User ‘alice’ has Administer rights. Access changes are logged via the Audit plugin as described below.”

---

# Job and Pipeline Configurations

## Evidence Items

All job and pipeline definitions reside under `$JENKINS_HOME/jobs/…` or folder/pipeline directories.
Each job’s `config.xml` (in `jobs/JOBNAME/config.xml`) shows its triggers, SCM repo, and build steps. Build history (logs and artifacts) is in `jobs/JOBNAME/builds/BUILD_NUMBER/` (`log`, `build.xml`, `changelog.xml`).
For Pipeline as Code, Jenkinsfiles in SCM and any shared library configurations (e.g. under `$JENKINS_HOME/casc/` or Jenkins UI) form evidence of version-controlled processes.

Two plugins enhance evidence:

* **JobConfigHistory** (records snapshots of each `config.xml` change)
* **Pipeline Configuration History** (saves Jenkinsfile and library changes per build)

## UI/Path

* `$JENKINS_HOME/jobs/JOBNAME/config.xml` (job definition)
* Pipeline jobs have Jenkinsfiles in SCM (documented by the job config)
* JobConfigHistory UI at `<jenkins_url>/jobConfigHistory` (if enabled)
* Pipeline Config History UI (Manage Jenkins or job sidebar)
* Build logs: `<job>/builds/<n>/log` (console output)

### Retention

Build logs and artifacts should be retained per policy (commonly ≥1 year); archived artifacts if audit-relevant (e.g. signed binaries). Job configs and their history should be kept indefinitely for traceability.

### Collection

Copy the entire `$JENKINS_HOME/jobs/` subtree or use `jenkins-cli get-job JOBNAME` (for each job). Use JobConfigHistory to export diffs or raw snapshots.
For pipelines, use PipelineConfigHistory plugin or SCM logs to capture Jenkinsfile changes.
Store fingerprints (`fingerprints/`) if files are tracked.

### Integrity

Verify job configs were not tampered: JobConfigHistory can identify unauthorized changes.
For each collected `config.xml`, compute a checksum. For build logs, ensure immutable storage or at least append-only.

### Sample Audit Statement

> “Job configurations were collected: e.g., `jobs/Deploy/config.xml` (hash XYZ) shows deployment steps. JobConfigHistory logs (accessible via Jenkins UI) confirm that on 2025-03-10 user ‘bob’ changed the build script. PipelineConfigHistory shows Jenkinsfile diff between builds #45 and #46, confirming proper versioning.”

---

# Credentials and Secrets Management

## Evidence Items

Jenkins credentials (passwords, tokens, SSH keys) are stored encrypted in `$JENKINS_HOME/credentials.xml` (with encryption keys in `$JENKINS_HOME/secrets/`).
Any credential binding in jobs (e.g. environment variables injections) should be noted.

Audit evidence includes:

* The `credentials.xml` file (itself encrypted – admin-only view)
* Settings from **Manage Jenkins → Credentials** (domains, users)

Jenkins does not expose secret values in plain text; only that they exist.

Evidence of secrets handling includes:

* Log events of credential usage (Audit Trail plugin logs credential IDs if enabled)
* Screenshots of credential configuration UI (without revealing values)

## UI/Path

* **Manage Jenkins → Credentials** (list of credential IDs and types)
* `$JENKINS_HOME/credentials.xml` (encrypted blob)
* Keys in `$JENKINS_HOME/secrets/` (e.g. `master.key`, `hudson.util.Secret`)
* Vault plugin or external secrets integrations if used

### Retention

Changes to credentials (add/delete) should be logged and retained. Keep historical copies of `credentials.xml` (encrypted form) for audit (the keys themselves are excluded from backups).

### Collection

Collect `credentials.xml` and `secrets/master.key` separately (master key is stored securely as per Jenkins backup guidance).
Document who has access to Manage Credentials.
Use the Credentials API:

```bash
curl -u user:token ${JENKINS_URL}/credentials/store/.../api/xml
```

To list credential IDs for auditing.

### Integrity

Verify only authorized admins have `Overall/Administer` (only they could add/remove creds). Jenkins encrypts credentials with AES; ensure `$JENKINS_HOME/secrets/` directory permissions are `0700`.

### Sample Audit Statement

> “The `credentials.xml` file (encrypted) was retrieved from Jenkins. It contains entries for credential IDs used in pipelines. We verified the corresponding `hudson.util.Secret` master key is not exposed. Audit logs (Audit Trail) show that credential ID ‘git-ssh-key’ was added by admin Alice on 2025-01-15.”

---

# Agent/Node Configurations

## Evidence Items

Jenkins nodes (agents) and their configurations (labels, launch method, usage) are stored under `$JENKINS_HOME/nodes/<nodename>/config.xml`.
This includes SSH keys or credentials for nodes. Jenkins also records node status in `$JENKINS_HOME/computer.xml` or via the API.

Audit-worthy info:

* List of all nodes (static vs ephemeral)
* Node security settings
* Node certificate usage

## UI/Path

* **Manage Jenkins → Manage Nodes** (lists agents)
* `$JENKINS_HOME/nodes/` directory with each node’s `config.xml`
* If using cloud or Kubernetes agents, relevant cloud config under **Manage Jenkins → Configure Clouds**

### Retention

Keep a record of node roster changes (added/removed) and agent node configs.

### Collection

Export `nodes/*/config.xml` or use Jenkins CLI `list-nodes`. Document who can spin up agents (e.g. only admins).

### Integrity

Ensure agent keys are secured; node changes should be logged (using Audit plugin).

### Sample Audit Statement

> “All Jenkins agents are documented: we collected `$JENKINS_HOME/nodes/agent01/config.xml` (hash XYZ), showing SSH launch. Agent configuration changes are captured by the audit trail. No new agents were added without ticketed approval.”

---

# Backup and Restore Records

## Evidence Items

Evidence of regular backups of Jenkins’ data is critical (ISO A.12.3). Backups should cover `$JENKINS_HOME` contents (configs, jobs, build records).
The ThinBackup plugin is a common solution: it adds a “ThinBackup” link under **Manage Jenkins**.
It can schedule full and differential backups, storing archives of `config.xml`, jobs, `credentials.xml`, and optionally plugins.

Evidence includes:

* Backup logs
* Timestamps of last backup
* Backup archives themselves

For example, a backup ZIP named `backup-2026-04-01.zip` containing a snapshot of `config.xml` and jobs.

## Figure

**Figure:** The ThinBackup plugin adds a “ThinBackup” entry under **Manage Jenkins → Tools and Actions** to trigger/manual backups and shows the status of recent backup operations.

## UI/Path

* **Manage Jenkins → ThinBackup** (if plugin installed)
* Backup scripts in OS cron
* Backup directory (e.g. `/var/backups/jenkins/`)

Jenkins config backup guidelines note to exclude the master key but to store it separately.

### Retention

Follow business continuity policy (e.g. weekly backups, keep ≥6 months of full backups). Store backups off-site or in immutable storage (A.17 continuity).

### Collection

Provide a copy of the latest backup archive (or its listing) and ThinBackup logs (found in Jenkins log or backup directory).
If backups are manual, audit the script (e.g. `/usr/local/bin/jenkins-backup.sh`). Confirm log entries like “Backup completed” in logs.

### Integrity

Verify that backups were successful (e.g. attempt a test restore). Use built-in checksum features (`tar` with MD5) or external FIM (file integrity monitoring) on backup files. Ensure the critical `master.key` is stored securely per Jenkins guidance.

### Sample Audit Statement

> “We retrieved the thinBackup configuration from Jenkins, showing daily full backups to `/mnt/jenkins-backups`. The directory contains archives (e.g. `backup-2026-05-01.tar.gz`) including `config.xml` and `credentials.xml`. Backup logs show no failures in the last 12 months. The Jenkins master key is stored in a vault offline, in accordance with best practices.”

---

# Build Artifacts and Fingerprints

## Evidence Items

If Jenkins archives build artifacts (e.g. with “Archive the artifacts” post-build), those files (e.g. binaries, reports) may be retained in `$JENKINS_HOME/jobs/JOB/builds/BUILD_NUMBER/archive/`.
The Jenkins fingerprinting subsystem (`fingerprints/`) records hashes of important files (e.g. JARs) and their usage across builds.

Evidence can include:

* The archived artifacts themselves (with hash verifications)
* Fingerprint metadata (shows which build produced which file)

## UI/Path

* `$JENKINS_HOME/jobs/*/builds/*/archive/` for stored artifacts
* **Manage Jenkins → Fingerprints** shows records

### Retention

Artifacts should be kept according to retention policy (often 1–3 years for audits). Use fingerprints to prove artifact origin across pipelines.

### Collection

Copy the necessary archives and fingerprint files. Record each artifact’s SHA256 (`sha256sum`) as evidence.

### Integrity

Fingerprints allow verification of artifact immutability. Ensure the fingerprint DB (`fingerprints/`) is included in backups.

### Sample Audit Statement

> “Retained build artifacts (e.g. `jobs/Release/builds/12/archive/myapp-1.2.3.tar.gz`) were collected; their hashes match the Jenkins fingerprint records, confirming integrity.”

---

# Mapping Artifacts to Controls

## ISO 27001

Each Jenkins artifact maps to Annex A controls.

Examples:

* User accounts and authentication relate to **A.9 (Access Control)**

  * A.9.2 (User registration)
  * A.9.4.2 (Secure log-on procedures)
  * A.9.2.3 (Management of privileges)

* Audit and system logs address:

  * A.12.4 (Logging and monitoring)
  * A.12.3 (Backup)

* Pipeline change history ties to:

  * A.14.2.2 (Change control procedures)
  * A.14.2.5 (Secure system engineering)

* Encryption of credentials relates to:

  * A.10.1 (Cryptographic controls)

* Backup and restore practices cover:

  * A.12.3.1 (Information backup)

We align specific artifacts with control clauses as shown in the table below.

## SOC 2

Jenkins evidence also addresses SOC 2 Trust Services Criteria under the Security category (common controls).

Examples:

* **Logical Access (CC6.1–CC6.3)**

  * User account records
  * RBAC settings
  * SSO/MFA integration

* **System Monitoring (CC7.1–CC7.2)**

  * Immutable logs of all builds/changes (system logs, audit trails)

* **Change Management (CC8.1)**

  * Pipeline code reviews
  * Approval gates (tracked in Jenkinsfiles/ConfigHistory)

* **Vendor Management (CC9.2)**

  * Ensuring plugins (third-party) are vetted and updated

Additionally, SOC 2 Confidentiality may be partly addressed by credential encryption evidence.

Overall, every Jenkins artifact above can be cited in an audit to satisfy a specific control.

---

# Artifact-to-Control Mapping Table

| Artifact                             | ISO 27001 Annex A                         | SOC 2 Trust Criteria                |
| ------------------------------------ | ----------------------------------------- | ----------------------------------- |
| System log (`jenkins.log`)           | A.12.4.1 (Event logging)                  | CC7.1–CC7.2 (System monitoring)     |
| Audit Trail log (user actions)       | A.12.4.1, A.9.4.2                         | CC6.1 (Access) + CC7.1              |
| Global config (`config.xml`)         | A.9.4.2 (Auth), A.14.2.2                  | CC6.1 (Access), CC8.1 (Change mgmt) |
| `credentials.xml` (encrypted)        | A.10.1.1 (Crypto), A.9.2.3                | CC6.3 (Privileged access)           |
| Job config & history                 | A.12.4.1, A.14.2.2                        | CC7.1, CC8.1                        |
| Pipeline definitions (`Jenkinsfile`) | A.14.2.2 (Dev security)                   | CC8.1 (Change mgmt)                 |
| Build logs & artifacts               | A.12.4.1, A.12.3.1                        | CC7.1, CC4 (Risk response)          |
| Access control settings              | A.9.1 (Policy), A.9.4.2                   | CC6.1, CC6.3 (Logical access)       |
| User/role assignments                | A.9.2.6 (Access reviews)                  | CC6.1–CC6.3 (Logical access)        |
| Node/agent configs                   | A.12.1.2 (Change policy)                  | CC7.1 (System monitoring)           |
| Plugin inventory & versions          | A.12.5.1 (Installation control), A.14.2.5 | CC6.1 (Access), CC8.1 (Change)      |
| Backup archives & logs               | A.12.3.1 (Backup)                         | CC4 (Risk response / Availability)  |
| Vault/secret usage logs              | A.9.3.1 (Passwords), A.10.1.1             | CC6.3 (Privileged access)           |

---

# Gaps & Compensating Controls

Jenkins has some limitations.

* Out-of-the-box it lacks immutable audit logging

  * Compensate by the Audit Trail plugin and/or external SIEM

* No built-in MFA or SSO

  * Mitigate via SAML/LDAP integration and enforce MFA on the IdP

* Jenkins itself is not SOC 2-certified

  * CloudBees CI is certified

* It cannot prove certain HR processes (e.g. periodic access reviews) automatically

  * Procedural controls (access review meetings, HR off-boarding policies) must supplement

* Jenkins backups exclude the `master.key` by design

  * Ensure this key is archived elsewhere securely

* For environment isolation gaps (e.g. multi-tenancy)

  * Use network segmentation or separate controllers

---

# Evidence Checklist (Prioritized)

1. **Jenkins System Log**

   * `/var/log/jenkins/jenkins.log` (or Windows `%JENKINS_HOME%/jenkins.out`)
   * Contains startup/shutdown and system events
   * Collect via SSH or Jenkins CLI
   * Retain ≥12 months
   * Audit Statement: “Verified system log retention and no anomalies.”

2. **Audit Trail Plugin Log**

   * File configured in Manage Jenkins (e.g. `/var/log/jenkins/audit-0.log`)
   * Records “who did what”
   * Ensure log rotation
   * Audit Statement: “Audit log shows user X configured job Y on date/time.”

3. **Global Config (`config.xml`)**

   * Located in `$JENKINS_HOME/config.xml`
   * Contains auth settings (realm, matrix roles, CSRF)
   * Download via SSH
   * Audit Statement: “Security realm is LDAP and Role-Based Auth is enabled.”

4. **User/Role Matrix**

   * Export from Manage Jenkins or copy `$JENKINS_HOME/users/*/config.xml`
   * Shows admin users
   * Audit Statement: “Only users A,B are in Admin role as of audit date.”

5. **Installed Plugins List**

   * From CLI `jenkins-cli list-plugins --versions` or Manager UI
   * Plus `$JENKINS_HOME/plugins/`
   * Audit Statement: “The plugin inventory was X as of the audit date. All are approved versions.”

6. **Job Configurations**

   * `jobs/JOBNAME/config.xml`
   * JobConfigHistory plugin records
   * Audit Statement: “Collected job configs; JobConfigHistory shows no unauthorized edits.”

7. **Pipeline Definitions**

   * Jenkinsfiles from SCM
   * PipelineConfigHistory entries
   * Audit Statement: “Pipeline code revisions tracked via PipelineConfigHistory.”

8. **Build Logs**

   * `jobs/JOBNAME/builds/BUILD_NUM/log`
   * Audit Statement: “Build logs for last 12 months were archived.”

9. **Archived Artifacts**

   * Files under `jobs/JOB/archive/*`
   * Check hashes
   * Audit Statement: “Artifact hashes match fingerprint records.”

10. **Credentials Store (`credentials.xml`)**

    * Encrypted creds file
    * Do not decrypt
    * Audit Statement: “Credentials IDs listed; encryption key stored separately.”

11. **Audit Records of Credentials**

    * Audit Trail logs for credential use
    * Audit Statement: “Audit Trail records show credential usage.”

12. **Node/Agent Configs**

    * Files in `$JENKINS_HOME/nodes/`
    * Audit Statement: “Agents are defined only on allowed hosts.”

13. **Backup Records**

    * ThinBackup status or backup archive
    * Audit Statement: “Last full backup successful; weekly schedule documented.”

14. **Jenkins Health Reports**

    * “Manage Jenkins” monitors and compliance plugins
    * Audit Statement: “Admin monitors reviewed quarterly.”

---

# Sample Evidence Files / Screenshots

## `jenkins.log`

System log file. Example:

`jenkins.log.2026-04-30`

Contains entries like:

```text
[2026-04-30 12:00:00][INFO][…] Jenkins started
```

Auditor should see contiguous log.

## `credentials.xml`

Encrypted credentials; example content `<credentials>` with placeholder fields (no plaintext).

## `config.xml`

Key excerpts:

```xml
<useSecurity>true</useSecurity>
<authorizationStrategy class="…Matrix…">
<permission>…
```

Showing policy.

## Screenshots

* Manage Jenkins → Plugin Manager listing installed plugins
* Manage Jenkins → ThinBackup page showing last backup date/status

## `audit-0.log`

Audit Trail output.

Example:

```text
2026-05-10 15:23:45.123 INFO user=jdoe action=Config.xml:update job=BuildProject
```

## Jenkinsfile diff

A side-by-side diff screenshot (from PipelineConfigHistory) showing pipeline code change between builds.

## Fingerprint data

Example entry in `$JENKINS_HOME/fingerprints/`.

---

# Auditor Request Templates

> “Please provide the following Jenkins artifacts for audit: the global configuration file (`config.xml`), security realm and authorization settings (screenshot of Configure Security page), list of all users and their roles (matrix), and `credentials.xml` (encrypted, without exposing secret values).”

> “Provide system logs for the last 12 months from the Jenkins controller (e.g. `/var/log/jenkins/jenkins.log`), including rotation archives.”

> “Provide copies of Jenkins build logs and artifacts for jobs labeled ‘Production’ from the last year. Also include any fingerprint records for those builds.”

> “Show evidence of Jenkins backups: e.g. ThinBackup schedule and a recent backup archive (with `config.xml`, job configs, and credentials files) along with logs of backup execution.”

> “Provide audit trail logs (or JobConfigHistory records) showing changes to job configurations and security settings, including who made each change and when.”

Use these as a starting point to solicit evidence from the Jenkins administrator.

---

# Mermaid Flowchart

```mermaid
flowchart TB
    A[Start: Identify Jenkins instance] --> B[Access Jenkins master];
    B --> C{Gather configuration data};
    C --> C1[JENKINS_HOME files (config.xml, jobs, plugins, etc.)];
    C --> C2[User/role definitions (config.xml/users files)];
    B --> D{Collect logs & history};
    D --> D1[System logs (jenkins.log, service logs)];
    D --> D2[Audit logs (Audit Trail plugin output)];
    D --> D3[JobConfigHistory & PipelineHistory outputs];
    B --> E{Retrieve credentials & secrets info};
    E --> E1[credentials.xml & secrets/master.key (separate)];
    E --> E2[Credential usage logs (if available)];
    B --> F{Retrieve backup evidence};
    F --> F1[ThinBackup logs / backup archives];
    F --> F2[Cron or script backup records];
    B --> G[Collect build artifacts/fingerprints];
    G --> G1[Build logs (jobs/*/builds/*/log)];
    G --> G2[Archived artifacts (jobs/*/archive)];
    G --> G3[Fingerprint files (fingerprints/)];
    A --> H[Verify integrity (hashes, signatures)];
    H --> I[Document collection and map to controls];
    I --> Z[End: Evidence Package complete];
```

**Figure:** Workflow for collecting Jenkins evidence. Boxes denote data sources (files, UI, plugins) and actions. Arrows show sequential collection steps: after identifying the Jenkins controller, gather configuration files, logs, credential info, backups, and build data, then verify integrity and document mappings.

---

# References

* Jenkins official documentation on logs and backup (system logs paths, backup/restore best practices)
* Jenkins Home directory structure (locations of `config.xml`, `jobs/…/builds/…`, `plugins/`, `credentials.xml`)
* Audit Trail and JobConfigHistory plugin docs (logging user actions and config changes)
* Pipeline Config History plugin doc (tracking Jenkinsfile changes)
* Storing Secrets and Jenkins Backup guidelines (encryption of credentials, `master.key` handling)
* Jenkins ThinBackup plugin documentation (backup schedules and scope)

# CrowdStrike Falcon Evidence Collection & Compliance Mapping

> Sanitized and converted from the original source document.
> All credentials and sensitive values have been removed.
> Source document: 

---

# Executive Summary

CrowdStrike Falcon continuously collects endpoint and cloud security telemetry that can be used as evidentiary artifacts for:

* Security investigations
* Compliance audits
* Incident response
* Asset management
* Change management
* Threat monitoring

Falcon generates:

* Endpoint telemetry logs
* Detection alerts
* Prevention/block actions
* Device inventories
* Audit trails
* Threat intelligence indicators
* Quarantine records
* Policy and configuration changes

These artifacts can be mapped to:

* ISO/IEC 27001 controls
* SOC 2 Trust Services Criteria

Falcon evidence is especially useful for:

* Event logging
* Security monitoring
* Incident management
* Asset inventory
* Access control
* Change management

---

# Key Compliance Areas Supported

| Compliance Area     | Falcon Capability                  |
| ------------------- | ---------------------------------- |
| Event Logging       | Telemetry + Alerts                 |
| Incident Response   | Detections + Investigation Context |
| Asset Management    | Device Inventory                   |
| Access Monitoring   | Audit Logs                         |
| Malware Protection  | Prevention Events                  |
| Change Management   | Policy & Admin Audit Trails        |
| Threat Monitoring   | IOC & Threat Intelligence          |
| Security Operations | Real-time Monitoring               |

---

# Falcon Evidence Types

## 1. Endpoint Telemetry Logs

Falcon sensors collect:

* Process execution
* Network connections
* File modifications
* Registry changes
* DNS queries
* HTTP activity

### Common Fields

* Process ID
* Executable path
* Parent process
* File hashes
* Source/Destination IP
* User ID
* Timestamp

### Collection Methods

* Falcon Data Replicator (FDR)
* Streaming APIs
* SIEM integrations

### Formats

* JSON
* CEF

### Default Retention

* ~7 days

### Compliance Value

Supports:

* ISO 27001 A.12.4.1 (Event Logging)
* SOC 2 CC7 (System Operations)

---

## 2. Alerts & Detections

Falcon detection engines generate alerts for:

* Malware
* Exploits
* Identity attacks
* Suspicious activity
* Behavioral anomalies

### Alert Fields

* Alert title
* Severity
* MITRE ATT&CK tactic
* Technique
* Timestamp
* Host ID
* User account
* File hashes
* Investigation links

### Collection Methods

* Alerts API
* Falcon Streaming API
* SIEM connectors

### Default Retention

* ~90 days

### Compliance Value

Supports:

* ISO 27001 A.16.1 (Incident Management)
* ISO 27001 A.12.4.1 (Logging)
* SOC 2 CC7 (Security Monitoring)

---

## 3. Prevention & Block Events

Falcon records prevention activities such as:

* Malware blocks
* Exploit prevention
* USB/device control blocks
* Network connection blocking

### Example Fields

* Action type
* Outcome
* File path
* Policy applied
* Timestamp

### Compliance Value

Supports:

* ISO 27001 A.12.2.1 (Malware Protection)
* SOC 2 CC7

---

## 4. Device & Sensor Inventory

Falcon maintains a live inventory of managed endpoints.

### Inventory Fields

* Device ID
* Hostname
* OS version
* IP address
* MAC address
* Sensor version
* Sensor status
* First seen
* Last seen

### Collection Methods

* Hosts API
* SIEM integrations

### Compliance Value

Supports:

* ISO 27001 A.8.1.1 (Asset Inventory)
* SOC 2 CC6 (Access Controls)

---

## 5. Sensor Health & Status

Sensor health data includes:

* Last check-in
* Online/offline state
* Telemetry ingestion status

### Compliance Value

Supports:

* ISO 27001 A.12.4
* SOC 2 Availability Monitoring

---

## 6. User Activity & Audit Logs

Falcon records:

* User logins
* Administrative changes
* API actions
* Policy modifications
* Role changes

### Audit Fields

* User ID
* Timestamp
* Action performed
* Resource modified

### Default Retention

* 1 year

### Compliance Value

Supports:

* ISO 27001 A.12.4.3
* SOC 2 CC6
* SOC 2 CC8

---

## 7. Policy & Configuration Snapshots

Policy exports may include:

* Prevention policies
* Sensor configuration
* Device control policies
* Allow/block lists

### Compliance Value

Supports:

* ISO 27001 A.12.5 (Change Management)
* SOC 2 CC8

---

## 8. API Audit Logs

All Falcon API activity is audited.

### Logged Details

* API client ID
* Endpoint accessed
* HTTP method
* Timestamp

### Compliance Value

Supports:

* ISO 27001 A.12.4
* SOC 2 CC6
* SOC 2 CC8

---

## 9. Quarantine Actions

Falcon logs quarantine activities including:

* File hash
* Device affected
* Quarantine timestamp
* Initiating user

### Compliance Value

Supports:

* ISO 27001 Incident Logging
* SOC 2 CC7

---

## 10. Threat Intelligence & IOC Data

Falcon Intelligence APIs provide:

* Malicious domains
* IP addresses
* File hashes
* Threat actor metadata
* Malware family details
* Kill chain stages

### Compliance Value

Supports:

* ISO 27001 A.16
* SOC 2 CC3 (Risk Assessment)

---

# ISO 27001 Control Mapping

| ISO 27001 Control            | Falcon Evidence               |
| ---------------------------- | ----------------------------- |
| A.12.4.1 Event Logging       | Alerts, telemetry, audit logs |
| A.12.4.3 Administrator Logs  | Console & API audit trails    |
| A.16.1 Incident Management   | Detections & investigations   |
| A.8.1.1 Asset Inventory      | Device inventory              |
| A.9 Access Control           | User activity & audit logs    |
| A.12.2 Malware Protection    | Prevention/block events       |
| A.12.5 Change Management     | Policy changes                |
| A.13 Communications Security | Network telemetry             |
| A.12.6 Vulnerability Mgmt    | Detection telemetry           |

---

# SOC 2 Mapping

| SOC 2 Criteria        | Falcon Evidence             |
| --------------------- | --------------------------- |
| CC3 Risk Assessment   | Threat intelligence         |
| CC6 Access Controls   | User activity & inventory   |
| CC7 System Operations | Alerts & telemetry          |
| CC8 Change Management | Policy changes & audit logs |

---

# Evidence Collection Checklist

## API Configuration

Enable API clients with minimum required scopes for:

* Alerts
* Devices
* Incidents
* Threat Intelligence
* Audit Logs

---

## Streaming & SIEM Integration

Configure:

* Falcon Data Replicator (FDR)
* SIEM connectors
* Syslog forwarding
* Kafka/SQS feeds

Recommended SIEMs:

* Splunk
* IBM QRadar
* Microsoft Sentinel
* Google Chronicle

---

## Sensor Configuration

Ensure:

* Latest sensor version
* Full telemetry enabled
* Device control enabled
* Streaming enabled
* No reduced functionality mode

---

## Retention Configuration

Default retention is limited:

| Data Type  | Default Retention |
| ---------- | ----------------- |
| Telemetry  | ~7 days           |
| Detections | ~90 days          |
| Audit Logs | 1 year            |

Recommended:

* SIEM archival
* Long-Term Repository (LTR)
* WORM storage

---

# Evidence Retention Recommendations

| Evidence Type       | Recommended Retention          |
| ------------------- | ------------------------------ |
| Alerts & Detections | 12–24 months                   |
| Telemetry Logs      | 6–12 months                    |
| Audit Logs          | 1–3 years                      |
| Device Inventory    | Current + historical snapshots |
| Threat Intel        | 1+ year                        |
| Policy Snapshots    | 1–3 years                      |

---

# Compensating Controls & Gaps

Falcon does **not** fully cover:

* Physical security logs
* Firewall/network IDS logs
* Vulnerability scanning
* Patch management
* Identity governance
* Data classification

Additional integrations are recommended.

---

# Validation & Audit Best Practices

## Log Integrity

* Use SHA-256 hashing
* Store logs on immutable/WORM storage
* Maintain chain-of-custody records

---

## Time Synchronization

Ensure:

* NTP synchronization
* UTC timestamps
* Consistent time sources

---

## Access Control

Restrict access to:

* API credentials
* Log archives
* SIEM administration

Use least privilege principles.

---

## Secure Transmission

Use:

* TLS encryption
* Secure syslog
* Authenticated collectors

---

# Recommended Falcon Evidence for Audits

## High Priority

* Alerts & Detections
* Audit Logs
* Device Inventory
* Prevention Events
* Threat Intelligence Feeds

## Medium Priority

* Policy Exports
* Sensor Health Reports
* Quarantine Records

## Optional / Advanced

* Memory dumps
* Registry collections
* Investigation timelines

---

# Example Evidence Package for ISO/SOC Audit

A complete audit evidence package may include:

```text
1. Falcon Detection Export (CSV/JSON)
2. Device Inventory Snapshot
3. User Activity Audit Logs
4. Prevention Policy Export
5. IOC Intelligence Report
6. SIEM Correlation Screenshots
7. Retention Policy Documentation
8. Log Integrity Verification Hashes
9. API Access Control Documentation
10. Incident Investigation Reports
```

---

# Mermaid Diagram — Evidence to Control Mapping

```mermaid
graph TD

A[Alerts & Detections] --> B[ISO 27001 A.12.4 Event Logging]
A --> C[ISO 27001 A.16 Incident Management]
A --> D[SOC 2 CC7 System Operations]

E[Telemetry Logs] --> B

F[Device Inventory] --> G[ISO 27001 A.8 Asset Inventory]
F --> H[SOC 2 CC6 Access Controls]

I[Audit Logs] --> J[SOC 2 CC8 Change Management]
I --> B

K[Threat Intelligence] --> L[SOC 2 CC3 Risk Assessment]

M[Prevention Events] --> N[ISO 27001 A.12.2 Malware Protection]
```

---

# Final Recommendations

Organizations using CrowdStrike Falcon for ISO 27001 and SOC 2 compliance should:

1. Enable complete telemetry collection
2. Configure SIEM integrations
3. Extend retention beyond default periods
4. Archive logs securely
5. Automate evidence exports
6. Validate log integrity regularly
7. Maintain documented evidence handling procedures

Falcon provides strong coverage for:

* Monitoring
* Detection
* Incident response
* Audit logging
* Asset visibility
* Security operations

However, it should be complemented with:

* Network security logging
* IAM governance
* Vulnerability management
* Physical security controls
* Long-term archival systems

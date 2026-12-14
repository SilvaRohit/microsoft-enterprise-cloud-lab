# Lab 03 — Microsoft Graph API & Employee Lifecycle Automation

## 1. Overview

This lab demonstrates Microsoft Entra ID administration and employee lifecycle automation using Microsoft Graph REST APIs, Python and certificate-based application authentication.

The implementation covers the Joiner-Mover-Leaver (JML) identity lifecycle, departmental access management, directory reporting and API pagination without requiring manual administration through the Entra Admin Center.

This lab builds upon the application identity and certificate authentication implemented in [Lab 02](02-app-registrations-and-service-principals.md).

**Status:** Completed — Lab implementation.

## 2. Objectives

- Authenticate Microsoft Graph API requests using certificate-based authentication.
- Retrieve and filter directory users and security groups.
- Automate employee account creation and attribute updates.
- Create departmental security groups and manage memberships.
- Disable employee accounts and revoke sign-in sessions.
- Generate directory reports using CSV export and API pagination.
- Understand application permissions and enterprise identity lifecycle management.

## 3. Architecture

```mermaid
flowchart TD
    A["Python Automation Scripts"] --> B["MSAL Certificate Authentication"]
    B --> C["Microsoft Entra ID"]
    C -->|"OAuth 2.0 Access Token"| A
    A -->|"HTTPS REST API"| D["Microsoft Graph API"]
    D --> E["User Management"]
    D --> F["Security Group Management"]
    D --> G["Session Management"]
    D --> H["Directory Reporting"]
    H --> I["CSV Export"]
```

The application authenticates using the OAuth 2.0 client credentials flow. Microsoft Entra ID validates the certificate-signed client assertion and issues an access token for Microsoft Graph.

The application operates independently of an interactive user session.

## 4. Lab Environment

| Component | Configuration |
|---|---|
| Identity Platform | Microsoft Entra ID |
| Licence | Microsoft Entra ID Free |
| Application | Enterprise-Integration-Lab |
| Authentication | Certificate-based authentication |
| OAuth Flow | Client Credentials |
| API | Microsoft Graph v1.0 |
| Programming Language | Python |
| Libraries | MSAL, Requests |
| Development Environment | macOS |
| Output Formats | JSON, CSV |

### Test Identities

| Employee | Department | Security Group |
|---|---|---|
| Finance User | Finance | SG-Finance |
| Procurement User | Procurement | SG-Procurement |
| HR User | Human Resources | SG-HR |

## 5. Microsoft Graph Application Permissions

| Permission | Purpose |
|---|---|
| User.Read.All | Retrieve directory users |
| User.ReadWrite.All | Create and update users |
| GroupMember.Read.All | Retrieve groups and memberships |
| Group.Create | Create security groups |
| GroupMember.ReadWrite.All | Add and remove group members |
| User.EnableDisableAccount.All | Enable or disable employee accounts |
| User.RevokeSessions.All | Revoke user sign-in sessions |

Administrator consent was granted for the application permissions required by each exercise.

Some read-only permissions overlap with broader write permissions and were retained for lab continuity. Production applications should use only the permissions required for their specific responsibilities.

## 6. Implementation

### 6.1 Directory User Retrieval and Filtering

Retrieved Microsoft Entra ID users using Microsoft Graph.

**Endpoint:**

```http
GET /v1.0/users
```

Tested OData query parameters:

- `$select` — Retrieve specific user attributes.
- `$filter` — Filter users by department or account status.
- `$count` — Retrieve the number of matching records.
- `$top` — Control the requested page size.
- `startswith()` — Filter users by name prefix.

**Script:** [graph-users.py](../scripts/python/graph-users.py)

![Directory user retrieval](../screenshots/integration/lab03-01-graph-user-retrieval.png)

![User filtering](../screenshots/integration/lab03-02-graph-user-filtering.png)

![User count](../screenshots/integration/lab03-03-graph-user-count.png)

### 6.2 Security Group Retrieval

Retrieved directory security groups and their memberships using Microsoft Graph.

```http
GET /v1.0/groups
GET /v1.0/groups/{group-id}/members
```

Validated security group properties, group filtering and direct membership retrieval.

**Script:** [graph-groups.py](../scripts/python/graph-groups.py)

![Group permissions](../screenshots/integration/lab03-04-graph-permission.png)

![Security group retrieval](../screenshots/integration/lab03-05-graph-group-retrieval.png)

![Group members](../screenshots/integration/lab03-06-graph-group-members.png)

### 6.3 Employee Account Creation — Joiner

Created a new HR employee account programmatically using Microsoft Graph.

```http
POST /v1.0/users
```

| Attribute | Value |
|---|---|
| Display Name | HR User |
| Department | Human Resources |
| Job Title | HR Officer |
| Office Location | Bangkok |
| Account Enabled | True |
| Force Password Change | True |

The temporary password was entered securely using Python's `getpass()` function rather than being stored in the source code.

**Expected HTTP response:** `201 Created`

**Script:** [graph-create-users.py](../scripts/python/graph-create-users.py)

![User write permission](../screenshots/integration/lab03-07-graph-user-write-permission.png)

![Employee account creation](../screenshots/integration/lab03-08-graph-user-creation.png)

![HR employee properties](../screenshots/integration/lab03-09-entra-hr-user-properties.png)

### 6.4 Employee Attribute Updates — Mover

Simulated an employee promotion and office relocation by updating the existing directory identity.

```http
PATCH /v1.0/users/{user-id}
```

| Attribute | Previous Value | Updated Value |
|---|---|---|
| Job Title | HR Officer | Senior HR Officer |
| Office Location | Bangkok | Phuket |

The existing user identity and Object ID were preserved.

**Expected HTTP response:** `204 No Content`

**Script:** [graph-update-user.py](../scripts/python/graph-update-user.py)

![Employee attribute update](../screenshots/integration/lab03-10-graph-user-update.png)

![Updated employee properties](../screenshots/integration/lab03-11-entra-updated-user-properties.png)

### 6.5 Departmental Security Group Creation

Created three assigned security groups using a single Python automation script.

```http
POST /v1.0/groups
```

| Security Group | Purpose |
|---|---|
| SG-Finance | Finance department access |
| SG-Procurement | Procurement department access |
| SG-HR | Human Resources department access |

Group configuration:

- `securityEnabled`: true
- `mailEnabled`: false
- `groupTypes`: []

**Expected HTTP response:** `201 Created`

**Script:** [graph-create-groups.py](../scripts/python/graph-create-groups.py)

![Group creation permission](../screenshots/integration/lab03-12-graph-group-create-permission.png)

![Automated group creation](../screenshots/integration/lab03-13-graph-security-group-creation.png)

![Departmental security groups](../screenshots/integration/lab03-14-entra-departmental-groups.png)

### 6.6 Automated Group Membership Assignment

Assigned employees to their respective departmental security groups.

```http
POST /v1.0/groups/{group-id}/members/$ref
```

```json
{
  "@odata.id": "https://graph.microsoft.com/v1.0/directoryObjects/USER_OBJECT_ID"
}
```

The `$ref` endpoint establishes a relationship between existing directory objects.

**Expected HTTP response:** `204 No Content`

**Script:** [graph-add-group-members.py](../scripts/python/graph-add-group-members.py)

![Group membership permission](../screenshots/integration/lab03-15-graph-group-membership-permission.png)

![Automated membership assignment](../screenshots/integration/lab03-16-graph-group-membership-assignment.png)

![Entra group membership](../screenshots/integration/lab03-17-entra-group-membership.png)

### 6.7 Automated Group Membership Reporting

Implemented a reporting script that discovers security groups and retrieves their members without manually specifying individual group Object IDs.

```http
GET /v1.0/groups
GET /v1.0/groups/{group-id}/members
```

| Membership Type | Description |
|---|---|
| Direct Membership | Objects directly assigned to a group |
| Transitive Membership | Direct and inherited membership through nested groups |

The implemented script reports direct memberships. Transitive membership was reviewed as an enterprise access management concept.

**Script:** [graph-group-members.py](../scripts/python/graph-group-members.py)

![Group membership report](../screenshots/integration/lab03-18-graph-group-membership-report.png)

### 6.8 Employee Offboarding — Leaver

Simulated an employee departure by disabling the HR account and revoking sign-in sessions.

**Disable account:**

```http
PATCH /v1.0/users/{user-id}
```

```json
{
  "accountEnabled": false
}
```

**Revoke sessions:**

```http
POST /v1.0/users/{user-id}/revokeSignInSessions
```

The directory identity was retained while new authentication was blocked. Existing access tokens and application-managed sessions may remain valid temporarily.

**Expected HTTP responses:**

- Account disabling: `204 No Content`
- Session revocation: `200 OK`

**Script:** [graph-disable-user.py](../scripts/python/graph-disable-user.py)

![Offboarding permissions](../screenshots/integration/lab03-19-graph-offboarding-permissions.png)

![Account disabling and session revocation](../screenshots/integration/lab03-21-graph-disable-user-revoke-sessions.png)

<!-- Screenshot not available: ![Disabled employee account](../screenshots/integration/lab03-21-entra-disabled-user.png) -->

### 6.9 Group Membership Removal

Removed the disabled HR employee from the departmental security group without deleting the directory identity.

```http
DELETE /v1.0/groups/{group-id}/members/{user-id}/$ref
```

**Expected HTTP response:** `204 No Content`

The `$ref` suffix is essential to ensure only the membership relationship is removed. Omitting it may delete the underlying directory object if the application has sufficient permissions.

**Script:** [graph-remove-group-member.py](../scripts/python/graph-remove-group-member.py)

![Group membership removal](../screenshots/integration/lab03-22-graph-remove-group-member.png)

![Membership removal verification](../screenshots/integration/lab03-23-entra-removed-group-membership.png)

### 6.10 Directory Reporting and CSV Export

Implemented automated directory reporting containing:

- Employee display name and username.
- Department and job title.
- Office location.
- Account status.
- Direct security group memberships.

The script follows `@odata.nextLink` to retrieve additional pages of directory users and memberships.

```mermaid
flowchart LR
    A["Microsoft Graph"] --> B["First Page"]
    B --> C{"NextLink exists?"}
    C -->|Yes| D["Retrieve Next Page"]
    D --> C
    C -->|No| E["Export CSV"]
```

Pagination can be validated by requesting a small page size using `$top=2`.

The generated `employee-directory.csv` is excluded from version control to protect directory information.

**Script:** [graph-export-users.py](../scripts/python/graph-export-users.py)

![Directory export](../screenshots/integration/lab03-24-graph-directory-export.png)

![Employee directory CSV](../screenshots/integration/lab03-25-employee-directory-csv.png)

<!-- Screenshot not available: ![API pagination](../screenshots/integration/lab03-26-graph-api-pagination.png) -->

## 7. Joiner-Mover-Leaver Lifecycle

```mermaid
flowchart LR
    subgraph Joiner
        A["Create Identity"] --> B["Configure Attributes"]
        B --> C["Assign Groups"]
    end

    subgraph Mover
        D["Update Attributes"] --> E["Review Access"]
        E --> F["Adjust Memberships"]
    end

    subgraph Leaver
        G["Disable Account"] --> H["Revoke Sessions"]
        H --> I["Remove Memberships"]
    end

    C --> D
    F --> G
```

| Lifecycle Stage | Business Requirement | Lab Implementation |
|---|---|---|
| Joiner | Employee onboarding | Account creation and group assignment |
| Mover | Employee role or location change | Attribute updates |
| Leaver | Employee departure | Account disabling, session revocation and membership removal |
| Governance | Directory visibility and auditing | User and group reporting |

Automated access adjustment during departmental transfers is a potential extension of the implemented operations.

## 8. Microsoft Graph REST API Summary

| HTTP Method | Endpoint | Operation |
|---|---|---|
| GET | `/users` | Retrieve users |
| GET | `/groups` | Retrieve groups |
| GET | `/groups/{id}/members` | Retrieve group members |
| GET | `/users/{id}/memberOf` | Retrieve direct memberships |
| POST | `/users` | Create employee |
| PATCH | `/users/{id}` | Update employee |
| POST | `/groups` | Create security group |
| POST | `/groups/{id}/members/$ref` | Assign membership |
| PATCH | `/users/{id}` | Disable employee |
| POST | `/users/{id}/revokeSignInSessions` | Revoke sessions |
| DELETE | `/groups/{id}/members/{id}/$ref` | Remove membership |

All endpoints use the Microsoft Graph v1.0 API.

### Common HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful request without response body |
| 400 | Invalid request or duplicate membership |
| 401 | Invalid or expired access token |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 429 | API throttling |

## 9. Script Execution

Install the required Python dependencies:

```bash
pip install -r scripts/python/requirements.txt
```

Configure the tenant and application identifiers:

```bash
export TENANT_ID="YOUR_TENANT_ID"
export CLIENT_ID="YOUR_CLIENT_ID"
```

Activate the Python virtual environment:

```bash
source ~/entra-lab-certs/.venv/bin/activate
```

Execute the required automation script from the repository root:

```bash
python scripts/python/graph-users.py
```

The certificate and private key are stored outside the repository.

Write-operation scripts should only be executed against authorized lab identities after reviewing the target Object IDs and payloads.

## 10. Enterprise Integration Use Case

The implemented Microsoft Graph operations can serve as the foundation for integrating an HR system or ERP with Microsoft Entra ID.

```mermaid
flowchart TD
    A["HR System / ERP"] --> B["Employee Lifecycle Event"]
    B --> C["Approval Workflow"]
    C --> D["Integration Service"]
    D --> E["Microsoft Graph API"]
    E --> F["Microsoft Entra ID"]
    F --> G["Employee Identities"]
    F --> H["Security Groups"]
    F --> I["Microsoft 365 Access"]
    D --> J["Audit Logs and Notifications"]
```

Potential enterprise integration technologies include:

- Azure Logic Apps.
- Azure Functions.
- Azure API Management.
- Microsoft Power Automate.
- Azure Key Vault and managed identities.

This architecture represents a proposed integration design rather than a deployed component of this lab.

In hybrid identity environments, employee accounts may instead be provisioned in on-premises Active Directory and synchronized to Microsoft Entra ID.

## 11. Security and Production Considerations

- Apply least-privilege Microsoft Graph permissions.
- Separate read-only reporting applications from privileged provisioning applications.
- Prefer managed identities or securely managed certificates for production workloads.
- Never commit private keys, passwords, access tokens or employee reports.
- Implement approval workflows for sensitive identity operations.
- Implement duplicate prevention, error handling and retry logic.
- Handle API throttling and pagination.
- Assign appropriate security group owners.
- Maintain centralized audit logging.
- Review and remove unnecessary application permissions after testing.

The current implementation is a controlled lab and is not intended for direct production deployment.

## 12. Key Outcomes

This lab demonstrates practical experience in:

- Microsoft Entra ID administration.
- Microsoft Graph REST API integration.
- OAuth 2.0 application authentication.
- Certificate-based workload identity.
- Python-based infrastructure and identity automation.
- Employee lifecycle management.
- Group-based access administration.
- Directory reporting and API pagination.

## 13. References

- [Microsoft Graph REST API](https://learn.microsoft.com/en-us/graph/overview)
- [Microsoft Graph Permissions Reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Microsoft Graph Paging](https://learn.microsoft.com/en-us/graph/paging)
- [Microsoft Identity Platform Client Credentials Flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)
- [Microsoft Entra Lifecycle Workflows](https://learn.microsoft.com/en-us/entra/id-governance/what-are-lifecycle-workflows)

---

**Lab:** Microsoft Enterprise Cloud Lab — 04

**Focus:** Identity Automation, Microsoft Graph API, Employee Lifecycle Management and Enterprise System Integration.
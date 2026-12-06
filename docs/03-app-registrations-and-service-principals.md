# Lab 03 — Microsoft Entra ID: App Registrations and Service Principals

## 1. Overview

This lab demonstrates enterprise application identity management, machine-to-machine authentication, API authorization and secure application integration using Microsoft Entra ID and Microsoft Graph.

The implementation covers both client secret and certificate-based authentication using the OAuth 2.0 client credentials flow.

Unlike interactive user authentication, application authentication enables backend services, automation scripts and enterprise applications to securely access authorized resources without requiring a user to sign in.

**Implementation Status:** Completed  
**Environment:** Microsoft Entra ID Free  
**Authentication Protocol:** OAuth 2.0  
**Target Resource:** Microsoft Graph API

---

## 2. Objectives

- Understand application registrations and service principals.
- Understand application objects and enterprise applications.
- Configure Microsoft Graph API permissions.
- Understand delegated and application permissions.
- Implement administrator consent.
- Authenticate applications using client secrets.
- Implement OAuth 2.0 client credentials flow.
- Validate API authorization and least privilege.
- Monitor service principal sign-ins.
- Implement certificate-based authentication using Python and MSAL.
- Compare enterprise application authentication methods.
- Troubleshoot authentication and authorization failures.

---

## 3. Architecture

```mermaid
flowchart TD
    subgraph Client["Client Environment - macOS"]
        A[Client Application]
        B[Client Secret]
        C[Locally Stored RSA Private Key]
        S[Signed JWT Client Assertion]

        A -->|Secret Authentication| B
        A -->|Certificate Authentication| C
        C -->|Sign Assertion| S
    end

    subgraph Identity["Microsoft Entra ID"]
        D[OAuth 2.0 Token Endpoint]
        E[Application Registration]
        F[Service Principal]
        P[Registered Public Certificate]

        E --- F
        E --- P
        D --- E
    end

    subgraph Resource["Microsoft Graph"]
        H[Microsoft Graph API]
        I[Application Permission - User.Read.All]
        J[Entra Directory Users]

        H -->|Validate Granted Permissions| I
        I --> J
    end

    B -->|Client ID and Secret Value| D
    S -->|Client ID and Signed Assertion| D
    D -->|OAuth Access Token| A
    A -->|Bearer Access Token| H
```

### 3.1 Architecture Description

The client application authenticates against Microsoft Entra ID using either a client secret or a certificate-based signed assertion.

For certificate authentication, the private key remains within the client environment. Microsoft Entra ID verifies the signed assertion using the registered public certificate.

Following successful authentication, Microsoft Entra ID issues an OAuth 2.0 access token.

The client application includes this token in its Microsoft Graph API request. Microsoft Graph validates the token and evaluates the granted application permissions before returning authorized directory information.

### 3.2 Security Boundaries

| Component | Responsibility |
|---|---|
| Client Application | Initiates authentication and API requests |
| Microsoft Entra ID | Authenticates application identities and issues tokens |
| Application Registration | Defines application identity and configuration |
| Service Principal | Represents the application within the tenant |
| Microsoft Graph | Validates access tokens and authorizes API operations |
| Directory Resources | Provides authorized directory information |

---

## 4. Lab Environment

| Component | Configuration |
|---|---|
| Identity Provider | Microsoft Entra ID |
| Directory | Default Directory |
| Licence | Microsoft Entra ID Free |
| Application Name | Enterprise-Integration-Lab |
| Application Type | Single Tenant |
| Authentication Protocol | OAuth 2.0 |
| OAuth Grant Type | Client Credentials |
| API Resource | Microsoft Graph |
| API Version | v1.0 |
| Application Permission | User.Read.All |
| Client Environment | macOS |
| Shell | Zsh |
| Command-Line Tools | cURL, jq, OpenSSL |
| Programming Language | Python |
| Authentication Library | Microsoft Authentication Library (MSAL) |
| Certificate Type | Self-signed RSA 2048-bit |
| Certificate Validity | 90 days |
| Test Users | Finance and Procurement |

---

## 5. Application Identity Concepts

### 5.1 Application Registration

An application registration defines the identity and configuration of an application within Microsoft Entra ID.

It contains configuration such as:

- Application ID
- Supported account types
- Authentication settings
- Redirect URIs
- Application credentials
- Requested API permissions

### 5.2 Service Principal

A service principal represents an application's identity within a specific Microsoft Entra tenant.

It enables administrators to manage application access, permissions, assignments and sign-in activity within that tenant.

### 5.3 Application Object vs Service Principal

| Feature | Application Object | Service Principal |
|---|---|---|
| Purpose | Application definition | Tenant-specific application identity |
| Portal Location | App registrations | Enterprise applications |
| Scope | Home tenant | Individual tenant |
| Application Configuration | Defines application settings | Tenant-specific configuration |
| API Permissions | Defines requested permissions | Represents granted access |
| Access Assignments | Application definition | Tenant-specific assignments |
| Sign-in Monitoring | Application identity reference | Service principal sign-in activity |
| Relationship | Application blueprint | Local instance of the application |

A multitenant application can have one application object in its home tenant and multiple service principals across different tenants.

```mermaid
flowchart TD
    A[Application Object - Home Tenant]
    A --> B[Service Principal - Tenant A]
    A --> C[Service Principal - Tenant B]
    A --> D[Service Principal - Tenant C]

    B --> E[Tenant A Resources]
    C --> F[Tenant B Resources]
    D --> G[Tenant C Resources]
```

The multitenant architecture above is conceptual. The application implemented in this lab is single-tenant.

### 5.4 Identity Identifiers

| Identifier | Description |
|---|---|
| Tenant ID | Unique identifier of the Microsoft Entra tenant |
| Application ID / Client ID | Unique identifier of the application |
| Application Object ID | Identifier of the application object |
| Service Principal Object ID | Identifier of the tenant-specific service principal |
| Client Secret Value | Confidential credential used to authenticate the application |
| Secret ID | Identifier of the client secret |
| Certificate Thumbprint | Identifier derived from the certificate |

The client secret value must not be confused with the secret ID.

### 5.5 Single-Tenant vs Multitenant Applications

| Feature | Single Tenant | Multitenant |
|---|---|---|
| Supported Organizations | One Entra tenant | Multiple Entra tenants |
| Typical Use Case | Internal enterprise applications | SaaS and cross-organization applications |
| Service Principal | Home tenant | Each participating tenant |
| Consent | Home tenant | Participating tenants |
| Management Complexity | Lower | Higher |
| Lab Status | Implemented | Conceptual |

---

## 6. Implementation — Client Secret Authentication

### 6.1 Create Application Registration

Navigate to:

Microsoft Entra ID → App registrations → New registration

Configure:

| Setting | Value |
|---|---|
| Name | Enterprise-Integration-Lab |
| Supported Account Types | Accounts in this organizational directory only |
| Application Type | Single Tenant |
| Redirect URI | Not configured |

Register the application and record the Application ID and Directory ID.

A redirect URI is not required for the OAuth 2.0 client credentials flow.

![Application Registration Overview](../screenshots/integration/01-App-registration-overview.png)

### 6.2 Verify Enterprise Application

Navigate to:

Microsoft Entra ID → Enterprise applications → All applications

Locate `Enterprise-Integration-Lab` and verify the associated service principal.

Compare the Application ID and Object ID between the application registration and enterprise application.

The Application ID identifies the same application, while the application object and service principal have separate Object IDs.

![Enterprise Application and Service Principal](../screenshots/integration/02-Enterprise-app-overview.png)

### 6.3 Configure Microsoft Graph API Permissions

Navigate to:

App registrations → Enterprise-Integration-Lab → API permissions

Select:

Add a permission → Microsoft Graph → Application permissions

Configure:

| API | Permission | Permission Type |
|---|---|---|
| Microsoft Graph | User.Read.All | Application |

The `User.Read.All` application permission allows the application to read directory user profiles without interactive user authentication.

### 6.4 Grant Administrator Consent

Select:

Grant admin consent for Default Directory

Confirm the consent request and verify that the permission status changes to:

```text
Granted for Default Directory
```

Configuring an application permission does not automatically authorize the application to use it.

Administrator consent is required for Microsoft Graph application permissions.

![Microsoft Graph API Permissions](../screenshots/integration/03-MicrosoftGraph-API-Permission.png)

### 6.5 Create Client Secret

Navigate to:

App registrations → Certificates & secrets → Client secrets

Create a client secret with an appropriate expiration period.

Copy the secret value immediately after creation.

Microsoft Entra ID does not display the complete secret value again after leaving the creation page.

| Attribute | Purpose |
|---|---|
| Description | Credential identification |
| Expiration | Credential validity period |
| Value | Actual authentication credential |
| Secret ID | Credential identifier |

![Client Secret Metadata](../screenshots/integration/04-Client-Secret-Metadata.png)

### 6.6 Configure Local Environment Variables

Configure the application identifiers:

```bash
export TENANT_ID="YOUR_TENANT_ID"
export CLIENT_ID="YOUR_CLIENT_ID"
```

Enter the client secret securely using Zsh:

```bash
read -s "CLIENT_SECRET?Enter client secret: "
echo
export CLIENT_SECRET
```

Verify that the secret variable is populated without exposing its value:

```bash
echo "Secret length: ${#CLIENT_SECRET}"
```

Tenant ID and Client ID can optionally be stored in `~/.zshrc` for persistence across terminal sessions.

Client secrets and access tokens must not be stored in shell configuration files or committed to source control.

### 6.7 Request OAuth 2.0 Access Token

Request an access token from Microsoft Entra ID:

```bash
TOKEN_RESPONSE=$(curl -s -X POST \
  "https://login.microsoftonline.com/${TENANT_ID}/oauth2/v2.0/token" \
  --data-urlencode "client_id=${CLIENT_ID}" \
  --data-urlencode "client_secret=${CLIENT_SECRET}" \
  --data-urlencode "scope=https://graph.microsoft.com/.default" \
  --data-urlencode "grant_type=client_credentials")
```

Verify the response without displaying the access token:

```bash
echo "$TOKEN_RESPONSE" | jq 'del(.access_token)'
```

Successful response observed during testing:

```json
{
  "token_type": "Bearer",
  "expires_in": 3599,
  "ext_expires_in": 3599
}
```

The token lifetime may vary depending on Microsoft Entra configuration.

![Successful OAuth Token Response](../screenshots/integration/05-Successful-Oath-Secret-Token-Response.png)

Extract the access token:

```bash
ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token')
```

### 6.8 OAuth 2.0 Client Credentials Flow

```mermaid
sequenceDiagram
    participant Client as Client Application
    participant Entra as Microsoft Entra ID
    participant Graph as Microsoft Graph API

    Client->>Entra: Client ID + Client Secret
    Entra->>Entra: Validate Application Credentials
    Entra-->>Client: OAuth 2.0 Access Token
    Client->>Graph: API Request + Bearer Token
    Graph->>Graph: Validate Token and Application Permissions
    Graph-->>Client: Authorized Directory Data
```

The client credentials flow is designed for machine-to-machine communication.

No interactive user authentication is required.

The `.default` scope requests the application permissions already granted for the specified resource.

### 6.9 Retrieve Directory Users

Execute the Microsoft Graph API request:

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/users?$select=displayName,userPrincipalName,department,accountEnabled' \
  | jq .
```

The application successfully retrieved directory users after administrator consent was granted.

The API response includes:

- Display name
- User principal name
- Department
- Account status

![Microsoft Graph API Directory Users](../screenshots/integration/06-GraphAPI-Response-Showing-Users.png)

The request retrieves a page of directory users. Larger directories may require pagination using `@odata.nextLink`.

### 6.10 Validate Unauthorized API Access

Test access to directory groups without granting group-related application permissions:

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/groups' \
  | jq .
```

Expected response when sufficient group permissions have not been granted:

```json
{
  "error": {
    "code": "Authorization_RequestDenied",
    "message": "Insufficient privileges to complete the operation."
  }
}
```

This negative test demonstrates that successful application authentication does not automatically authorize access to every Microsoft Graph resource.

![Principle of Least Privilege Validation](../screenshots/integration/07-principle-of-least-privilege-test.png)

### 6.11 Monitor Service Principal Sign-ins

Navigate to:

Microsoft Entra ID → Monitoring & health → Sign-in logs → Service principal sign-ins

Locate the `Enterprise-Integration-Lab` application.

Review available information:

- Application identity
- Authentication status
- Target resource
- Source IP address
- Credential information
- Sign-in timestamp
- Failure details

![Service Principal Sign-in Logs](../screenshots/integration/08-sevice-principle-signin-logs.png)

Available log information and retention depend on tenant licensing and configuration.

---

## 7. Certificate-Based Application Authentication

### 7.1 Overview

Certificate-based application authentication uses asymmetric cryptography instead of a shared client secret.

The application uses its private key to sign a JWT client assertion.

Microsoft Entra ID verifies the signature using the registered public certificate.

The private key is never transmitted to Microsoft Entra ID.

### 7.2 Generate RSA Certificate

Create a protected directory outside the Git repository:

```bash
mkdir -p ~/entra-lab-certs
chmod 700 ~/entra-lab-certs
cd ~/entra-lab-certs
```

Generate a self-signed RSA certificate:

```bash
openssl req -x509 \
  -newkey rsa:2048 \
  -keyout enterprise-lab.key \
  -out enterprise-lab.crt \
  -sha256 \
  -days 90 \
  -nodes \
  -subj "/CN=Enterprise-Integration-Lab"
```

Restrict private key access:

```bash
chmod 600 enterprise-lab.key
```

Verify certificate information:

```bash
openssl x509 -in enterprise-lab.crt \
  -noout -subject -dates -fingerprint -sha256
```

Generated files:

| File | Purpose | Classification |
|---|---|---|
| enterprise-lab.key | RSA private key | Confidential |
| enterprise-lab.crt | Public certificate | Public |

Certificate storage:

```text
~/entra-lab-certs/
├── enterprise-lab.key
├── enterprise-lab.crt
└── .venv/
```

The private key is unencrypted for this controlled lab and protected through filesystem permissions.

Production implementations should use stronger private-key protection, such as a protected key store, hardware-backed security or an appropriate managed identity.

### 7.3 Upload Public Certificate

Navigate to:

App registrations → Enterprise-Integration-Lab → Certificates & secrets → Certificates

Upload:

```text
enterprise-lab.crt
```

Verify:

- Certificate thumbprint
- Start date
- Expiration date
- Certificate description

Never upload or publish the private key.

![Certificate Metadata and Registration](../screenshots/integration/09-Certificate-Metada.png)

### 7.4 Certificate Authentication Flow

```mermaid
sequenceDiagram
    participant App as Python Application
    participant Key as Local Private Key
    participant Entra as Microsoft Entra ID
    participant Graph as Microsoft Graph

    App->>Key: Sign JWT Client Assertion
    Key-->>App: Signed Assertion
    App->>Entra: Client ID and Signed Assertion
    Entra->>Entra: Verify Signature Using Public Certificate
    Entra-->>App: OAuth 2.0 Access Token
    App->>Graph: API Request with Bearer Token
    Graph->>Graph: Validate Token and Permissions
    Graph-->>App: Authorized Directory Data
```

### 7.5 Configure Python Environment

Create and activate a Python virtual environment:

```bash
cd ~/entra-lab-certs

python3 -m venv .venv

source .venv/bin/activate
```

Install the required libraries:

```bash
pip install msal requests
```

The required dependencies are maintained in:

[requirements.txt](../scripts/python/requirements.txt)

```text
msal
requests
```

| Library | Purpose |
|---|---|
| msal | Microsoft identity authentication and token acquisition |
| requests | HTTP requests to Microsoft Graph |

The `os`, `json`, `subprocess` and `pathlib` modules are included in the Python standard library.

### 7.6 Python Implementation

The reusable implementation is available at:

[certificate-auth.py](../scripts/python/certificate-auth.py)

```python
import os
import json
import msal
import requests
import subprocess
from pathlib import Path

# Application configuration
tenant_id = os.environ["TENANT_ID"]
client_id = os.environ["CLIENT_ID"]

# Certificate location
base = Path.home() / "entra-lab-certs"

# Load private key
private_key = (base / "enterprise-lab.key").read_text()

# Retrieve certificate thumbprint
thumbprint = subprocess.check_output([
    "openssl", "x509",
    "-in", str(base / "enterprise-lab.crt"),
    "-noout", "-fingerprint", "-sha1"
]).decode().strip().split("=")[1].replace(":", "")

# Initialize MSAL application
app = msal.ConfidentialClientApplication(
    client_id=client_id,
    authority=f"https://login.microsoftonline.com/{tenant_id}",
    client_credential={
        "private_key": private_key,
        "thumbprint": thumbprint
    }
)

# Request OAuth 2.0 access token
result = app.acquire_token_for_client(
    scopes=["https://graph.microsoft.com/.default"]
)

# Verify authentication
if "access_token" in result:
    print("Certificate authentication successful")

    # Retrieve Microsoft Entra ID users
    response = requests.get(
        "https://graph.microsoft.com/v1.0/users",
        headers={
            "Authorization": f"Bearer {result['access_token']}"
        },
        params={
            "$select": "displayName,userPrincipalName,department,accountEnabled"
        },
        timeout=30
    )

    print("HTTP Status:", response.status_code)
    print()

    # Display formatted JSON response
    print(json.dumps(response.json(), indent=2))

else:
    print("Certificate authentication failed")
    print(result.get("error"))
    print(result.get("error_description"))
```

The script uses the SHA-1 certificate thumbprint as a certificate identifier for the existing MSAL configuration. This is distinct from the SHA-256 signature used when generating the certificate.

### 7.7 Execute Certificate Authentication

From the repository root:

```bash
source ~/entra-lab-certs/.venv/bin/activate
```

Install dependencies:

```bash
pip install -r scripts/python/requirements.txt
```

Verify that the required environment variables are configured:

```bash
echo "$TENANT_ID"
echo "$CLIENT_ID"
```

Execute the Python script:

```bash
python scripts/python/certificate-auth.py
```

Successful result:

```text
Certificate authentication successful
HTTP Status: 200
```

The application successfully authenticated using its certificate and retrieved Microsoft Entra directory users without requiring the client secret.

![Successful Certificate-Based Authentication](../screenshots/integration/10-Successful-Certificate-Token-Response.png)

### 7.8 Implementation Summary

The Python implementation performs the following operations:

1. Reads Tenant ID and Client ID from environment variables.
2. Loads the locally stored private key.
3. Retrieves the certificate thumbprint using OpenSSL.
4. Initializes the MSAL confidential client application.
5. Requests an OAuth 2.0 access token using certificate credentials.
6. Calls Microsoft Graph to retrieve directory users.
7. Displays the HTTP status and formatted JSON response.

The private key remains outside the Git repository.

---

## 8. Microsoft Graph API

### 8.1 Overview

Microsoft Graph provides a unified REST API for accessing supported Microsoft cloud services, including Microsoft Entra ID and Microsoft 365.

Base endpoint:

```text
https://graph.microsoft.com/v1.0
```

```mermaid
flowchart TD
    A[Enterprise Application]
    B[Microsoft Entra ID]
    C[Microsoft Graph API]

    A -->|Authentication| B
    B -->|Access Token| A
    A -->|Authorized API Request| C

    C --> D[Entra ID]
    C --> E[Exchange Online]
    C --> F[SharePoint]
    C --> G[Microsoft Teams]
    C --> H[Microsoft Intune]
    C --> I[OneDrive]
```

The architecture illustrates supported Microsoft Graph service integrations. Only Entra directory user retrieval and authorization testing were implemented in this lab.

Other services require appropriate permissions, service availability and licensing.

### 8.2 Common Microsoft Graph API Operations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /users | Retrieve directory users |
| POST | /users | Create users |
| PATCH | /users/{id} | Update user attributes |
| DELETE | /users/{id} | Delete users |
| GET | /groups | Retrieve directory groups |
| POST | /groups | Create groups |
| GET | /groups/{id}/members | Retrieve group members |
| GET | /devices | Retrieve registered devices |
| GET | /subscribedSkus | Retrieve licence subscriptions |
| POST | /users/{id}/sendMail | Send email |

Additional operations require appropriate API permissions and will be covered in subsequent labs.

### 8.3 Microsoft Graph vs Azure Resource Manager

| Feature | Microsoft Graph | Azure Resource Manager |
|---|---|---|
| Endpoint | graph.microsoft.com | management.azure.com |
| Primary Scope | Identity and Microsoft 365 | Azure infrastructure |
| Directory User Management | Supported | Not supported |
| Microsoft 365 Management | Supported operations | Not supported |
| Virtual Machine Management | Not supported | Supported |
| Virtual Network Management | Not supported | Supported |
| Azure Storage Resource Management | Not supported | Supported |
| Authentication Provider | Microsoft Entra ID | Microsoft Entra ID |
| Authorization | Graph permissions and applicable service controls | Azure RBAC and applicable resource controls |

Both APIs use Microsoft Entra ID for authentication but manage different resources and require resource-specific access tokens.

---

## 9. Authentication and Authorization Comparisons

### 9.1 Delegated vs Application Permissions

| Feature | Delegated Permissions | Application Permissions |
|---|---|---|
| Identity | Application and user | Application |
| User Context | Required | Not required |
| Typical OAuth Flow | Authorization Code | Client Credentials |
| Token Claim | scp | roles |
| Access Scope | Granted permissions and applicable user privileges | Granted application permissions |
| Administrator Consent | Depends on permission and tenant policy | Required for Microsoft Graph application permissions |
| Typical Use Case | Interactive applications | Backend services and automation |
| Example | Read signed-in user's profile | Read directory user profiles |
| Lab Status | Conceptual | Implemented |

```mermaid
flowchart LR
    subgraph Delegated["Delegated Permissions"]
        U[Signed-in User] --> A[Application]
        A --> G[Microsoft Graph]
    end

    subgraph Application["Application Permissions"]
        S[Backend Service] --> P[Service Principal]
        P --> M[Microsoft Graph]
    end
```

### 9.2 Client Secret vs Certificate vs Managed Identity

| Feature | Client Secret | Certificate | Managed Identity |
|---|---|---|---|
| Credential | Shared secret | Public/private key pair | Azure-managed identity |
| Authentication | Secret value | Signed client assertion | Azure identity service |
| Cryptography | Shared credential | Asymmetric cryptography | Platform-managed |
| Credential Rotation | Application-managed | Application-managed | Azure-managed |
| Credential Storage | Secret store | Protected private key store | Managed by Azure |
| Local Execution | Supported | Supported | Not directly supported |
| Operational Complexity | Low | Medium | Low for supported workloads |
| Credential Exposure Risk | Depends on secret protection | Depends on private key protection | Reduced application-managed credential exposure |
| Production Suitability | Acceptable with appropriate controls | Suitable with protected keys | Preferred for supported Azure workloads |
| Premium Entra Licence | Not required for basic authentication | Not required for basic authentication | Not required for basic authentication |
| Lab Status | Implemented | Implemented | Future implementation |

Managed identities will be explored in a separate Azure lab.

### 9.3 OAuth 2.0 Authorization Flows

| Flow | Typical Use Case | User Context |
|---|---|---|
| Authorization Code with PKCE | Web, desktop and mobile applications | Required |
| Client Credentials | Backend services and automation | Not required |
| Device Code | Command-line applications | Required |
| On-Behalf-Of | API calling another API on behalf of a user | Required |

The client credentials flow was implemented in this lab.

### 9.4 OAuth 2.0 vs OpenID Connect vs SAML

| Feature | OAuth 2.0 | OpenID Connect | SAML 2.0 |
|---|---|---|---|
| Primary Purpose | Authorization | User authentication | Federated authentication and SSO |
| Data Format | Access token format depends on implementation | JWT ID token | XML assertion |
| Common Use Case | API access | Modern application sign-in | Enterprise application SSO |
| User Identity Information | Not the primary purpose | Supported through identity claims | Supported through assertions |
| Machine-to-Machine Access | Client credentials flow | Not its primary purpose | Not its primary purpose |
| Lab Status | Implemented | Conceptual | Conceptual |

OAuth 2.0 provides an authorization framework. In the client credentials flow, Microsoft Entra ID also authenticates the confidential client before issuing an access token.

OpenID Connect extends OAuth 2.0 to provide user authentication and identity information.

SAML is commonly used for federated enterprise application single sign-on.

### 9.5 Authentication vs Authorization

| Feature | Authentication | Authorization |
|---|---|---|
| Purpose | Verify identity | Determine permitted access |
| Question | Who are you? | What can you access? |
| Lab Example | Validate client secret or certificate | Evaluate User.Read.All permission |
| Failure Example | AADSTS7000215 | Authorization_RequestDenied |

A successful access token request does not guarantee that the application has sufficient permissions to access every API endpoint.

### 9.6 Access Token vs ID Token vs Refresh Token

| Token | Purpose |
|---|---|
| Access Token | Authorizes access to a protected API |
| ID Token | Provides information about an authenticated user |
| Refresh Token | Obtains new access tokens in supported user-based flows |

The OAuth 2.0 client credentials flow returns an access token. It does not normally issue an ID token or refresh token.

When the access token expires, the application authenticates again using its application credentials.

---

## 10. Troubleshooting

### 10.1 Invalid Client Secret

**Observed error:**

```text
AADSTS7000215: Invalid client secret provided.
```

**Error category:** Authentication failure

**Cause:**

Microsoft Entra ID rejected the application credential.

Possible causes include:

- Incorrect client secret value.
- Secret ID used instead of the secret value.
- Incorrect environment variable.
- Credential associated with a different application.

**Resolution:**

1. Generated a new client secret.
2. Copied the correct secret value.
3. Updated the local environment variable.
4. Requested a new OAuth 2.0 access token.

**Result:** Authentication successful.

### 10.2 Insufficient API Permissions

**Observed error:**

```text
Authorization_RequestDenied
Insufficient privileges to complete the operation.
```

**Error category:** Authorization failure

**Root cause:**

The `User.Read.All` application permission was configured, but its consent status was:

```text
Not granted for Default Directory
```

The application successfully authenticated and received an access token, but Microsoft Graph rejected the API request because the required permission had not been granted.

**Resolution:**

1. Granted administrator consent.
2. Verified the permission status.
3. Requested a fresh access token.
4. Retested the Microsoft Graph API endpoint.

**Result:** Directory user retrieval successful.

### 10.3 Environment Variables Missing After Terminal Restart

Environment variables exported manually in a terminal are not retained after the terminal session closes.

To persist non-secret identifiers:

```bash
nano ~/.zshrc
```

Add:

```bash
# Microsoft Entra ID Lab
export TENANT_ID="YOUR_TENANT_ID"
export CLIENT_ID="YOUR_CLIENT_ID"
```

Reload the configuration:

```bash
source ~/.zshrc
```

Verify:

```bash
echo "$TENANT_ID"
echo "$CLIENT_ID"
```

Client secrets and access tokens should remain temporary.

### 10.4 Python Dependency Errors

If Python cannot locate MSAL or Requests, activate the virtual environment:

```bash
source ~/entra-lab-certs/.venv/bin/activate
```

From the repository root, install the dependencies:

```bash
pip install -r scripts/python/requirements.txt
```

### 10.5 Troubleshooting Summary

| Issue | Category | Corrective Action |
|---|---|---|
| AADSTS7000215 | Authentication | Verify client secret value |
| Authorization_RequestDenied | Authorization | Verify permissions and admin consent |
| Missing environment variables | Configuration | Export identifiers or reload .zshrc |
| Missing Python modules | Dependency | Activate virtual environment and install dependencies |
| Certificate not found | Configuration | Verify certificate directory and filenames |
| Expired credential | Credential lifecycle | Renew or replace credential |
| Expired access token | Token lifecycle | Request a new access token |

The first two errors were observed and resolved during implementation. The remaining entries provide additional troubleshooting guidance.

---

## 11. Test Results

| Test | Expected Result | Status |
|---|---|---|
| Application Registration | Application object created | Passed |
| Enterprise Application | Associated service principal available | Passed |
| API Permission Configuration | User.Read.All configured | Passed |
| Administrator Consent | Permission granted | Passed |
| Client Secret Authentication | Access token issued | Passed |
| Directory User Retrieval | Authorized API response | Passed |
| Unauthorized Group Access | Access denied | Completed |
| Service Principal Monitoring | Sign-in activity reviewed | Completed |
| Certificate Generation | RSA key and certificate generated | Passed |
| Certificate Registration | Public certificate uploaded | Passed |
| Certificate Authentication | Access token issued | Passed |
| Certificate-Based API Access | HTTP 200 response | Passed |
| JSON Response Formatting | Readable directory output | Passed |

### Implementation Scope

| Capability | Status |
|---|---|
| Single-Tenant Application | Implemented |
| Application Permissions | Implemented |
| OAuth 2.0 Client Credentials | Implemented |
| Client Secret Authentication | Implemented |
| Certificate Authentication | Implemented |
| Microsoft Graph Read Operations | Implemented |
| Delegated Permissions | Conceptual |
| OpenID Connect | Conceptual |
| SAML SSO | Conceptual |
| Managed Identity | Planned |
| Microsoft Graph Write Operations | Planned |

---

## 12. Security Considerations

### 12.1 Principle of Least Privilege

Applications should receive only the permissions required to perform their intended operations.

The application implemented in this lab uses `User.Read.All` for directory user retrieval.

Unnecessary permissions such as directory-wide write access should not be granted.

### 12.2 Credential Management

- Protect client secrets and private keys.
- Use appropriate credential expiration periods.
- Establish credential rotation procedures.
- Monitor credential usage.
- Remove expired and unused credentials.
- Prefer managed identities for supported Azure workloads.
- Use protected private-key storage for production applications.

Both client secret and certificate credentials are retained temporarily for subsequent controlled lab testing.

Either credential can independently authenticate the same application with its granted permissions.

### 12.3 Source Control Security

Never commit the following to GitHub:

- Client secret values
- Private keys
- OAuth access tokens
- Refresh tokens
- Passwords
- Confidential environment files

Recommended Git exclusions:

```gitignore
.env
.env.*
*.key
*.pem
*.pfx
*.p12
.venv/
venv/
__pycache__/
```

The private key and Python virtual environment are stored outside the repository.

### 12.4 Session Cleanup

Clear temporary credentials from the terminal after testing:

```bash
unset CLIENT_SECRET ACCESS_TOKEN TOKEN_RESPONSE
```

Deactivate the Python virtual environment:

```bash
deactivate
```

### 12.5 Production Recommendations

| Lab Implementation | Production Recommendation |
|---|---|
| Self-signed RSA certificate | Protected certificate and key lifecycle management |
| Local private key | Protected key store or hardware-backed security |
| Manual credential rotation | Automated rotation where supported |
| Local Python execution | Controlled automation platform |
| Manual sign-in review | Centralized monitoring and alerting |
| Temporary client secret | Managed identity or certificate where appropriate |
| Shared lab application | Separate application identities by workload and environment |

---

## 13. Implementation Evidence

The following screenshots document the application identity configuration, authentication methods, API authorization and security validation performed throughout this lab.

| No. | Implementation Evidence | Screenshot |
|---|---|---|
| 01 | Application registration | [View](../screenshots/integration/01-App-registration-overview.png) |
| 02 | Enterprise application and service principal | [View](../screenshots/integration/02-Enterprise-app-overview.png) |
| 03 | Microsoft Graph API permissions | [View](../screenshots/integration/03-MicrosoftGraph-API-Permission.png) |
| 04 | Client secret metadata | [View](../screenshots/integration/04-Client-Secret-Metadata.png) |
| 05 | OAuth 2.0 client secret authentication | [View](../screenshots/integration/05-Successful-Oath-Secret-Token-Response.png) |
| 06 | Microsoft Graph directory user retrieval | [View](../screenshots/integration/06-GraphAPI-Response-Showing-Users.png) |
| 07 | Principle of least privilege validation | [View](../screenshots/integration/07-principle-of-least-privilege-test.png) |
| 08 | Service principal sign-in monitoring | [View](../screenshots/integration/08-sevice-principle-signin-logs.png) |
| 09 | Certificate registration and metadata | [View](../screenshots/integration/09-Certificate-Metada.png) |
| 10 | Certificate-based authentication using Python MSAL | [View](../screenshots/integration/10-Successful-Certificate-Token-Response.png) |

### Implementation Files

| File | Description |
|---|---|
| [certificate-auth.py](../scripts/python/certificate-auth.py) | Certificate-based Microsoft Graph authentication |
| [requirements.txt](../scripts/python/requirements.txt) | Python dependency configuration |

---

## 14. Enterprise Use Cases

The concepts implemented in this lab support enterprise scenarios such as:

- Automated employee onboarding and offboarding.
- Directory reporting and auditing.
- Departmental access provisioning.
- Microsoft 365 licence management.
- ERP and HR system integration.
- Scheduled administrative automation.
- Secure backend API communication.
- Application identity lifecycle management.
- Security monitoring and compliance reporting.

### 14.1 Proposed ERP and Microsoft Entra Integration

```mermaid
flowchart TD
    A[HR or ERP Application]
    B[Integration Service]
    C[Microsoft Entra ID]
    D[Microsoft Graph API]

    A -->|Employee Information| B
    B -->|Application Authentication| C
    C -->|OAuth Access Token| B
    B -->|Authorized API Request| D

    D --> E[Create Employee Account]
    D --> F[Assign Department Groups]
    D --> G[Assign Available Licences]
    D --> H[Update Employee Attributes]
    D --> I[Disable Departed Employee]
```

This architecture represents a proposed future integration between an enterprise ERP system and Microsoft Entra ID.

The application identity and authentication foundation has been implemented in this lab. Automated employee lifecycle management and ERP integration have not yet been implemented.

---

## 15. Key Learnings

- Application identities are distinct from human identities.
- Application registrations and service principals serve different purposes.
- Configured permissions and granted permissions are not the same.
- Administrator consent is essential for Microsoft Graph application permissions.
- OAuth 2.0 enables secure access to protected APIs.
- Authentication and authorization are separate security processes.
- Certificate authentication removes the need to transmit a shared client secret.
- Private keys must remain protected within the client environment.
- Least privilege limits the resources an authenticated application can access.
- Microsoft Graph enables programmatic administration and enterprise application integration.
- Application identity monitoring is essential for security and troubleshooting.
- Managed identities reduce the need for application-managed credentials in supported Azure environments.

---

## 16. Next Lab

**Lab 04 — Microsoft Graph API**

The next lab will focus on practical directory administration and employee lifecycle management.

Planned implementation:

- Retrieve and filter directory users.
- Retrieve security groups.
- Create test employee accounts.
- Update employee attributes.
- Create departmental security groups.
- Manage group membership.
- Disable test employee accounts.
- Export directory information for reporting.
- Validate API permissions for read and write operations.

These operations will establish the foundation for PowerShell automation and future ERP integration.

---

## 17. References

- [Application and service principal objects in Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity-platform/app-objects-and-service-principals)
- [OAuth 2.0 client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)
- [Microsoft Graph overview](https://learn.microsoft.com/en-us/graph/overview)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Microsoft Graph authentication and authorization](https://learn.microsoft.com/en-us/graph/auth/auth-concepts)
- [Microsoft identity platform certificate credentials](https://learn.microsoft.com/en-us/entra/identity-platform/certificate-credentials)
- [Microsoft Authentication Library for Python](https://learn.microsoft.com/en-us/entra/msal/python/)
- [Microsoft identity platform OpenID Connect](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc)
- [Microsoft Entra sign-in logs](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins)
- [Managed identities for Azure resources](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

---

**Lab Status:** Completed

**Next Implementation:** Microsoft Graph API — Employee Lifecycle Management

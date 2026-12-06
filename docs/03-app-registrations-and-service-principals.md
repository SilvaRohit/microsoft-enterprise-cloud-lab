# Lab 03 — Microsoft Entra ID: App Registrations and Service Principals

## 1. Overview

This lab demonstrates application identity management, machine-to-machine authentication, API authorization and secure application integration using Microsoft Entra ID and Microsoft Graph.

The implementation covers both client secret and certificate-based authentication using the OAuth 2.0 client credentials flow.

Unlike interactive user authentication, application authentication allows backend services, automation scripts and enterprise applications to securely access authorized resources without requiring a user to sign in.

**Implementation status:** Completed  
**Environment:** Microsoft Entra ID Free  
**Authentication protocol:** OAuth 2.0  
**Target resource:** Microsoft Graph API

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

## 3. Architecture

```mermaid
flowchart TD
    A[Client Application - macOS Terminal]
    B[Client Secret]
    C[Certificate Private Key]
    D[Microsoft Entra ID]
    E[Application Registration]
    F[Service Principal]
    G[OAuth 2.0 Access Token]
    H[Microsoft Graph API]
    I[API Permission - User.Read.All]
    J[Finance User]
    K[Procurement User]

    A --> B
    A --> C
    B --> D
    C --> D
    D --- E
    E --- F
    D --> G
    G --> A
    A -->|Bearer Token| H
    H --> I
    I --> J
    I --> K
```

The client application authenticates against Microsoft Entra ID using either a client secret or a signed certificate-based assertion. Entra ID issues an OAuth 2.0 access token, which the client uses to access Microsoft Graph.

Microsoft Graph validates the access token and evaluates the granted permissions before returning directory information.

## 4. Lab Environment

| Component | Configuration |
|---|---|
| Identity Provider | Microsoft Entra ID |
| Directory | Default Directory |
| Application Name | Enterprise-Integration-Lab |
| Application Type | Single Tenant |
| Authentication Protocol | OAuth 2.0 |
| OAuth Grant Type | Client Credentials |
| API Resource | Microsoft Graph |
| API Version | v1.0 |
| Application Permission | User.Read.All |
| Client Environment | macOS |
| Command-Line Tools | cURL, jq, OpenSSL |
| Programming Language | Python |
| Authentication Library | MSAL |
| Test Users | Finance and Procurement |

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

It allows administrators to manage the application's access, permissions, assignments and sign-in activity within that tenant.

### 5.3 Application Object vs Service Principal

| Feature | Application Object | Service Principal |
|---|---|---|
| Purpose | Application definition | Tenant-specific application identity |
| Portal Location | App registrations | Enterprise applications |
| Scope | Home tenant | Individual tenant |
| Application Configuration | Yes | Tenant-specific configuration |
| Access Management | Defines requested permissions | Holds granted access and assignments |
| Sign-in Monitoring | Application identity reference | Service principal sign-in activity |
| Relationship | Application blueprint | Local instance of the application |

A multitenant application can have one application object in its home tenant and multiple service principals across different tenants.

### 5.4 Identity Identifiers

| Identifier | Description |
|---|---|
| Tenant ID | Unique identifier of the Microsoft Entra tenant |
| Application ID / Client ID | Unique identifier of the application |
| Application Object ID | Identifier of the application object |
| Service Principal Object ID | Identifier of the tenant-specific service principal |
| Client Secret Value | Credential used to authenticate the application |
| Secret ID | Identifier of the client secret |
| Certificate Thumbprint | Identifier derived from the certificate |

The client secret value must not be confused with the secret ID.

## 6. Implementation

### 6.1 Create Application Registration

Navigate to:

Microsoft Entra ID → App registrations → New registration

Configure:

| Setting | Value |
|---|---|
| Name | Enterprise-Integration-Lab |
| Supported Account Types | Single Tenant |
| Redirect URI | Not configured |

Register the application and record the Application ID and Directory ID.

A redirect URI is not required for the OAuth 2.0 client credentials flow.

### 6.2 Verify Enterprise Application

Navigate to:

Microsoft Entra ID → Enterprise applications → All applications

Locate `Enterprise-Integration-Lab` and verify the associated service principal.

Compare the Application ID and Object ID between the application registration and enterprise application.

### 6.3 Configure Microsoft Graph Permissions

Navigate to:

App registrations → Enterprise-Integration-Lab → API permissions

Add the following permission:

| API | Permission | Permission Type |
|---|---|---|
| Microsoft Graph | User.Read.All | Application |

This permission allows the application to read directory user profiles without interactive user authentication.

### 6.4 Grant Administrator Consent

Select:

Grant admin consent for Default Directory

Confirm the consent request and verify that the permission status changes to:

`Granted for Default Directory`

Configuring an application permission does not automatically authorize the application to use it. Administrator consent is required for Microsoft Graph application permissions.

### 6.5 Create Client Secret

Navigate to:

App registrations → Certificates & secrets → Client secrets

Create a client secret with an appropriate expiration period.

Copy the secret value immediately after creation.

Microsoft Entra ID does not display the complete secret value again after leaving the creation page.

### 6.6 Configure Local Environment Variables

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

Client secrets and access tokens must not be stored in shell configuration files.

### 6.7 Request OAuth 2.0 Access Token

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

Extract the access token:

```bash
ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token')
```

### 6.8 Retrieve Directory Users

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/users?$select=displayName,userPrincipalName,department,accountEnabled' \
  | jq .
```

The application successfully retrieved directory users after administrator consent was granted.

The API response includes user attributes such as display name, user principal name, department and account status.

### 6.9 Validate Unauthorized API Access

Test access to directory groups without granting group-related application permissions:

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/groups' \
  | jq .
```

Expected response when no sufficient group permissions are granted:

```json
{
  "error": {
    "code": "Authorization_RequestDenied",
    "message": "Insufficient privileges to complete the operation."
  }
}
```

This test demonstrates the principle of least privilege and the distinction between successful authentication and authorized resource access.

### 6.10 Monitor Service Principal Sign-ins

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

Available log information and retention depend on tenant licensing and configuration.

## 7. Certificate-Based Authentication

### 7.1 Overview

Certificate-based application authentication uses asymmetric cryptography instead of a shared client secret.

The application uses its private key to sign a JWT client assertion. Microsoft Entra ID verifies the signature using the registered public certificate.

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

| File | Purpose |
|---|---|
| enterprise-lab.key | Confidential RSA private key |
| enterprise-lab.crt | Public certificate |

The private key is unencrypted for this controlled lab and protected through filesystem permissions. Production implementations should use stronger key protection.

### 7.3 Upload Public Certificate

Navigate to:

App registrations → Enterprise-Integration-Lab → Certificates & secrets → Certificates

Upload `enterprise-lab.crt`.

Verify the certificate thumbprint, validity period and expiration date.

Never upload or publish the private key.

### 7.4 Certificate Authentication Flow

```mermaid
sequenceDiagram
    participant App as Python Application
    participant Entra as Microsoft Entra ID
    participant Graph as Microsoft Graph

    App->>App: Sign JWT assertion using private key
    App->>Entra: Client ID and signed assertion
    Entra->>Entra: Verify signature using public certificate
    Entra-->>App: OAuth 2.0 access token
    App->>Graph: API request with Bearer token
    Graph->>Graph: Validate token and permissions
    Graph-->>App: Authorized directory data
```

### 7.5 Configure Python Environment

```bash
cd ~/entra-lab-certs

python3 -m venv .venv

source .venv/bin/activate

pip install msal requests
```

The required Python dependencies are maintained in:

[requirements.txt](../scripts/python/requirements.txt)

```text
msal
requests
```

### 7.6 Python Implementation

The complete implementation is available at:

[certificate-auth.py](../scripts/python/certificate-auth.py)

The script performs the following operations:

1. Reads Tenant ID and Client ID from environment variables.
2. Loads the locally stored private key.
3. Retrieves the certificate thumbprint using OpenSSL.
4. Initializes the MSAL confidential client application.
5. Requests an OAuth 2.0 access token using certificate credentials.
6. Calls Microsoft Graph to retrieve directory users.
7. Displays the HTTP status and formatted JSON response.

Run the script:

```bash
python certificate-auth.py
```

Successful result:

```text
Certificate authentication successful
HTTP Status: 200
```

The application successfully authenticated using its certificate and retrieved Microsoft Entra directory users without requiring the client secret.

## 8. Microsoft Graph API

Microsoft Graph provides a unified REST API for accessing supported Microsoft cloud services, including Microsoft Entra ID and Microsoft 365.

Base endpoint:

```text
https://graph.microsoft.com/v1.0
```

### 8.1 Common API Operations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /users | Retrieve directory users |
| POST | /users | Create users |
| PATCH | /users/{id} | Update user attributes |
| DELETE | /users/{id} | Delete users |
| GET | /groups | Retrieve directory groups |
| GET | /devices | Retrieve registered devices |
| GET | /subscribedSkus | Retrieve licence subscriptions |

Only directory user retrieval and unauthorized group access testing are within the practical scope of this lab. Additional operations require appropriate permissions and will be covered in subsequent labs.

### 8.2 Microsoft Graph vs Azure Resource Manager

| Feature | Microsoft Graph | Azure Resource Manager |
|---|---|---|
| Endpoint | graph.microsoft.com | management.azure.com |
| Primary Scope | Identity and Microsoft 365 | Azure infrastructure |
| Directory User Management | Supported | Not supported |
| Microsoft 365 Management | Supported operations | Not supported |
| Virtual Machine Management | Not supported | Supported |
| Virtual Network Management | Not supported | Supported |
| Authentication Provider | Microsoft Entra ID | Microsoft Entra ID |

## 9. Authentication and Authorization Comparisons

### 9.1 Delegated vs Application Permissions

| Feature | Delegated Permissions | Application Permissions |
|---|---|---|
| Identity | Application and user | Application |
| User Sign-in | Required for initial user authorization | Not required |
| Typical OAuth Flow | Authorization Code | Client Credentials |
| Token Claim | scp | roles |
| Access Scope | Granted permissions and applicable user privileges | Granted application permissions |
| Administrator Consent | Depends on permission and tenant policy | Required for Microsoft Graph application permissions |
| Typical Use Case | Interactive applications | Backend services and automation |
| Example | Read signed-in user's profile | Read directory user profiles |

Application permissions were implemented in this lab. Delegated permissions were studied conceptually.

### 9.2 Client Secret vs Certificate vs Managed Identity

| Feature | Client Secret | Certificate | Managed Identity |
|---|---|---|---|
| Credential | Shared secret | Public/private key pair | Azure-managed identity |
| Cryptography | Shared credential | Asymmetric cryptography | Platform-managed |
| Authentication Method | Secret value | Signed client assertion | Azure identity service |
| Manual Credential Rotation | Required | Required | Not required by application |
| Credential Storage | Application or secret store | Protected private key store | Managed by Azure |
| Local Execution | Supported | Supported | Not directly supported |
| Operational Complexity | Low | Medium | Low for supported workloads |
| Production Suitability | Acceptable with appropriate controls | Suitable with protected keys | Preferred for supported Azure workloads |
| Premium Entra Licence | Not required for basic authentication | Not required for basic authentication | Not required for basic authentication |
| Lab Status | Implemented | Implemented | Future implementation |

Managed identities will be explored in a separate Azure lab.

### 9.3 OAuth 2.0 Authentication Flows

| Flow | Typical Use Case | User Interaction |
|---|---|---|
| Authorization Code with PKCE | Web, desktop and mobile applications | Required |
| Client Credentials | Backend services and automation | Not required |
| Device Code | Command-line applications | Required |
| On-Behalf-Of | API calling another API on behalf of a user | User context required |

The client credentials flow was implemented in this lab.

### 9.4 Authentication vs Authorization

| Feature | Authentication | Authorization |
|---|---|---|
| Purpose | Verify identity | Determine permitted access |
| Question | Who are you? | What can you access? |
| Lab Example | Validate client secret or certificate | Evaluate User.Read.All permission |
| Failure Example | AADSTS7000215 | Authorization_RequestDenied |

A successful access token request does not guarantee that the application has sufficient permissions to access every API endpoint.

## 10. Troubleshooting

### 10.1 Invalid Client Secret

**Observed error:**

```text
AADSTS7000215: Invalid client secret provided.
```

**Cause:**

Microsoft Entra ID rejected the application credential. Possible causes include an incorrect secret value, use of the secret ID instead of the secret value, or an invalid credential.

**Resolution:**

- Generated a new client secret.
- Copied the correct secret value.
- Updated the local environment variable.
- Requested a new OAuth 2.0 access token.

**Result:** Authentication successful.

### 10.2 Insufficient API Permissions

**Observed error:**

```text
Authorization_RequestDenied
Insufficient privileges to complete the operation.
```

**Root cause:**

The `User.Read.All` application permission was configured, but its consent status was:

```text
Not granted for Default Directory
```

**Resolution:**

- Granted administrator consent.
- Verified the permission status.
- Requested a fresh access token.
- Retested the Microsoft Graph API endpoint.

**Result:** Directory user retrieval successful.

### 10.3 Environment Variables Missing

Environment variables exported manually in a terminal are not retained after the terminal session closes.

To persist non-secret identifiers:

```bash
nano ~/.zshrc
```

Add:

```bash
export TENANT_ID="YOUR_TENANT_ID"
export CLIENT_ID="YOUR_CLIENT_ID"
```

Reload the configuration:

```bash
source ~/.zshrc
```

Client secrets and access tokens should remain temporary.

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

## 12. Security Considerations

- Apply the principle of least privilege.
- Grant only the API permissions required by the application.
- Review application permissions and administrator consent regularly.
- Protect client secrets and private keys.
- Never commit credentials or access tokens to source control.
- Monitor service principal sign-in activity.
- Establish credential expiration and rotation procedures.
- Prefer managed identities for supported Azure-hosted workloads.
- Use protected certificate storage for production applications.
- Redact sensitive directory information from public screenshots.

Both client secret and certificate credentials are retained temporarily for subsequent controlled lab testing. Either credential can independently authenticate the application.

Unused credentials should be removed when testing is completed.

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

Clear temporary credentials from the terminal after testing:

```bash
unset CLIENT_SECRET ACCESS_TOKEN TOKEN_RESPONSE
```

## 13. Implementation Evidence

Screenshots are maintained in:

`../screenshots/integration/`

Implementation evidence includes:

- Application registration overview
- Enterprise application overview
- Microsoft Graph application permissions
- Administrator consent status
- Client secret configuration
- Successful OAuth token response
- Microsoft Graph directory user response
- Unauthorized API access response
- Service principal sign-in activity
- Certificate generation and registration
- Successful certificate-based authentication

## 14. Enterprise Use Cases

The concepts implemented in this lab support enterprise scenarios such as:

- Automated employee onboarding and offboarding
- Directory reporting and auditing
- Departmental access provisioning
- Microsoft 365 licence management
- ERP and HR system integration
- Scheduled administrative automation
- Secure backend API communication
- Application identity lifecycle management

These scenarios will be explored in subsequent labs.

## 15. Key Learnings

- Application identities are distinct from human identities.
- Application registrations and service principals serve different purposes.
- Configured permissions and granted permissions are not the same.
- OAuth 2.0 enables secure access to protected APIs.
- Authentication and authorization are separate security processes.
- Certificate authentication removes the need to transmit a shared client secret.
- Least privilege limits the resources an authenticated application can access.
- Microsoft Graph enables programmatic administration and enterprise application integration.

## 16. Next Lab

**Lab 04 — Microsoft Graph API**

The next lab will focus on practical directory administration, employee onboarding, group management, user lifecycle operations and reporting.

## 17. References

- [Application and service principal objects](https://learn.microsoft.com/en-us/entra/identity-platform/app-objects-and-service-principals)
- [OAuth 2.0 client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)
- [Microsoft Graph overview](https://learn.microsoft.com/en-us/graph/overview)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Microsoft identity platform certificate credentials](https://learn.microsoft.com/en-us/entra/identity-platform/certificate-credentials)
- [Microsoft Authentication Library for Python](https://learn.microsoft.com/en-us/entra/msal/python/)
- [Managed identities for Azure resources](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

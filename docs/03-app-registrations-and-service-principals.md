# Lab 03 — Microsoft Entra ID: App Registrations and Service Principals

## 1. Overview

This lab demonstrates application identity management, machine-to-machine authentication and API authorization using Microsoft Entra ID and Microsoft Graph.

The implementation covers client secret and certificate-based authentication using the OAuth 2.0 client credentials flow.

**Environment:** Microsoft Entra ID Free  
**Status:** Completed

## 2. Architecture

```mermaid
flowchart TD
    subgraph Client["Client Environment - macOS"]
        A[Client Application]
        B[Client Secret]
        C[Local RSA Private Key]
        S[Signed JWT Assertion]

        A --> B
        A --> C
        C -->|Sign Assertion| S
    end

    subgraph Identity["Microsoft Entra ID"]
        D[OAuth 2.0 Token Endpoint]
        E[Application Registration]
        F[Service Principal]
        P[Public Certificate]

        D --- E
        E --- F
        E --- P
    end

    B -->|Client Credentials| D
    S -->|Signed Assertion| D
    D -->|Access Token| A
    A -->|Bearer Token| G[Microsoft Graph API]
    G -->|Validate Permissions| H[Directory Users]
```

Microsoft Entra ID authenticates the application and issues an access token. Microsoft Graph validates the token and evaluates the granted application permissions.

The certificate private key remains within the client environment.

## 3. Lab Environment

| Component | Configuration |
|---|---|
| Identity Provider | Microsoft Entra ID |
| Application | Enterprise-Integration-Lab |
| Application Type | Single Tenant |
| OAuth Flow | Client Credentials |
| API Resource | Microsoft Graph v1.0 |
| Application Permission | User.Read.All |
| Client Platform | macOS |
| Tools | cURL, jq, OpenSSL |
| Programming Language | Python |
| Authentication Library | MSAL |
| Certificate | Self-signed RSA 2048-bit |
| Certificate Validity | 90 days |

## 4. Implementation — Client Secret Authentication

### 4.1 Application Registration

Navigation:

Entra ID → App registrations → New registration

| Setting | Configuration |
|---|---|
| Name | Enterprise-Integration-Lab |
| Account Type | Single Tenant |
| Redirect URI | Not configured |

A redirect URI is not required for the client credentials flow.

![Application Registration](../screenshots/integration/lab03-01-App-registration-overview.png)

### 4.2 Service Principal Verification

Navigation:

Entra ID → Enterprise applications → All applications

Verified the service principal associated with the application registration.

![Enterprise Application](../screenshots/integration/lab03-02-Enterprise-app-overview.png)

The application object defines the application configuration, while the service principal represents its identity within the tenant.

### 4.3 API Permissions and Administrator Consent

Navigation:

App registrations → API permissions → Microsoft Graph

Configured:

| Permission | Type |
|---|---|
| User.Read.All | Application |

Granted administrator consent for Default Directory.

![Microsoft Graph API Permissions](../screenshots/integration/lab03-03-MicrosoftGraph-API-Permission.png)

Configured permissions do not become effective application permissions until the required consent is granted.

### 4.4 Client Secret Configuration

Navigation:

App registrations → Certificates & secrets → Client secrets

Created a client secret and recorded its value securely.

![Client Secret Metadata](../screenshots/integration/lab03-04-Client-Secret-Metadata.png)

The secret value is the authentication credential. The secret ID is only its identifier.

### 4.5 Request OAuth 2.0 Access Token

Configure application identifiers:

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

Request an access token:

```bash
TOKEN_RESPONSE=$(curl -s -X POST \
  "https://login.microsoftonline.com/${TENANT_ID}/oauth2/v2.0/token" \
  --data-urlencode "client_id=${CLIENT_ID}" \
  --data-urlencode "client_secret=${CLIENT_SECRET}" \
  --data-urlencode "scope=https://graph.microsoft.com/.default" \
  --data-urlencode "grant_type=client_credentials")
```

Display token metadata without exposing the access token:

```bash
echo "$TOKEN_RESPONSE" | jq 'del(.access_token)'
```

![Successful OAuth Token Response](../screenshots/integration/lab03-05-Successful-Oath-Secret-Token-Response.png)

Extract the access token:

```bash
ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token')
```

### 4.6 Retrieve Directory Users

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/users?$select=displayName,userPrincipalName,department,accountEnabled' \
  | jq .
```

Successfully retrieved directory user information using the granted `User.Read.All` application permission.

![Microsoft Graph Directory Users](../screenshots/integration/lab03-06-GraphAPI-Response-Showing-Users.png)

Larger directories may require pagination using `@odata.nextLink`.

### 4.7 Validate Least Privilege

Attempted to retrieve directory groups without granting group-related application permissions.

```bash
curl -s \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  'https://graph.microsoft.com/v1.0/groups' \
  | jq .
```

Expected result:

```text
Authorization_RequestDenied
Insufficient privileges to complete the operation.
```

![Least Privilege Validation](../screenshots/integration/lab03-07-principle-of-least-privilege-test.png)

Successful authentication does not automatically authorize access to every API resource.

### 4.8 Monitor Service Principal Sign-ins

Navigation:

Entra ID → Monitoring & health → Sign-in logs → Service principal sign-ins

Reviewed application authentication activity and available sign-in information.

![Service Principal Sign-in Logs](../screenshots/integration/lab03-08-sevice-principle-signin-logs.png)

## 5. Implementation — Certificate Authentication

### 5.1 Generate RSA Certificate

Create a protected directory outside the Git repository:

```bash
mkdir -p ~/entra-lab-certs
chmod 700 ~/entra-lab-certs
cd ~/entra-lab-certs
```

Generate the certificate:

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

Protect the private key:

```bash
chmod 600 enterprise-lab.key
```

| File | Purpose |
|---|---|
| enterprise-lab.key | Confidential private key |
| enterprise-lab.crt | Public certificate |

The private key is unencrypted for this controlled lab. Production workloads require stronger private-key protection.

### 5.2 Register Public Certificate

Navigation:

App registrations → Certificates & secrets → Certificates

Uploaded `enterprise-lab.crt` and verified certificate metadata.

![Certificate Registration](../screenshots/integration/lab03-09-Certificate-Metada.png)

The private key is never uploaded to Microsoft Entra ID.

### 5.3 Certificate Authentication Flow

```mermaid
sequenceDiagram
    participant A as Python Application
    participant E as Microsoft Entra ID
    participant G as Microsoft Graph

    A->>A: Sign JWT Using Private Key
    A->>E: Client ID and Signed Assertion
    E->>E: Verify Using Public Certificate
    E-->>A: OAuth Access Token
    A->>G: API Request with Bearer Token
    G->>G: Validate Token and Permissions
    G-->>A: Authorized Directory Data
```

### 5.4 Python Environment

Create a virtual environment:

```bash
cd ~/entra-lab-certs
python3 -m venv .venv
source .venv/bin/activate
```

The Python dependencies are maintained in:

[requirements.txt](../scripts/python/requirements.txt)

```text
msal
requests
```

From the repository root:

```bash
pip install -r scripts/python/requirements.txt
```

### 5.5 Python Implementation

The complete implementation is available in:

[certificate-auth.py](../scripts/python/certificate-auth.py)

The script performs the following operations:

1. Reads Tenant ID and Client ID from environment variables.
2. Loads the locally stored RSA private key.
3. Retrieves the certificate thumbprint.
4. Authenticates using MSAL.
5. Requests a Microsoft Graph access token.
6. Retrieves directory users and displays formatted JSON.

Execute from the repository root:

```bash
source ~/entra-lab-certs/.venv/bin/activate

python scripts/python/certificate-auth.py
```

Successful result:

```text
Certificate authentication successful
HTTP Status: 200
```

![Successful Certificate Authentication](../screenshots/integration/lab03-10-Successful-Certificate-Token-Response.png)

The application successfully accessed Microsoft Graph without using the client secret.

## 6. Technical Comparisons

### 6.1 Application Object vs Service Principal

| Feature | Application Object | Service Principal |
|---|---|---|
| Purpose | Application definition | Tenant-specific identity |
| Portal | App registrations | Enterprise applications |
| Scope | Home tenant | Individual tenant |
| Permissions | Requested permissions | Granted access |
| Relationship | Application blueprint | Local application instance |

### 6.2 Delegated vs Application Permissions

| Feature | Delegated | Application |
|---|---|---|
| Identity | Application and user | Application |
| User Context | Required | Not required |
| Typical OAuth Flow | Authorization Code | Client Credentials |
| Token Claim | scp | roles |
| Use Case | Interactive applications | Backend automation |
| Lab Status | Conceptual | Implemented |

### 6.3 Client Secret vs Certificate vs Managed Identity

| Feature | Client Secret | Certificate | Managed Identity |
|---|---|---|---|
| Credential | Shared secret | Public/private key | Azure-managed |
| Authentication | Secret value | Signed assertion | Azure identity service |
| Rotation | Application-managed | Application-managed | Azure-managed |
| Local Execution | Supported | Supported | Not directly supported |
| Production Preference | When necessary | Protected certificate | Preferred for supported Azure workloads |
| Lab Status | Implemented | Implemented | Planned |

### 6.4 OAuth 2.0 vs OpenID Connect vs SAML

| Protocol | Primary Purpose | Typical Use Case |
|---|---|---|
| OAuth 2.0 | Authorization | API access |
| OpenID Connect | User authentication | Modern application sign-in |
| SAML 2.0 | Federated authentication | Enterprise SSO |

### 6.5 Authentication vs Authorization

| Feature | Authentication | Authorization |
|---|---|---|
| Purpose | Verify identity | Determine permitted access |
| Example | Validate client secret | Evaluate User.Read.All |
| Failure | Invalid client credential | Insufficient API permissions |

### 6.6 Microsoft Graph vs Azure Resource Manager

| Feature | Microsoft Graph | Azure Resource Manager |
|---|---|---|
| Endpoint | graph.microsoft.com | management.azure.com |
| Scope | Identity and Microsoft 365 | Azure infrastructure |
| User Management | Supported | Not supported |
| VM Management | Not supported | Supported |
| Authorization | Graph permissions | Azure RBAC |

## 7. Troubleshooting

### 7.1 Invalid Client Secret

Observed error:

```text
AADSTS7000215: Invalid client secret provided.
```

Resolution:

- Generated a replacement client secret.
- Used the secret value instead of its identifier.
- Updated the environment variable.
- Requested a new access token.

### 7.2 Insufficient API Permissions

Observed error:

```text
Authorization_RequestDenied
Insufficient privileges to complete the operation.
```

Root cause: `User.Read.All` was configured but administrator consent had not been granted.

Resolution:

- Granted administrator consent.
- Verified permission status.
- Requested a fresh access token.
- Retested Microsoft Graph successfully.

### 7.3 Environment Variable Persistence

Exported environment variables are lost when the terminal session closes.

Non-secret identifiers can be stored in `~/.zshrc`:

```bash
export TENANT_ID="YOUR_TENANT_ID"
export CLIENT_ID="YOUR_CLIENT_ID"
```

Reload the configuration:

```bash
source ~/.zshrc
```

Never store client secrets or access tokens in shell configuration files.

## 8. Validation Results

| Test | Status |
|---|---|
| Application registration | Passed |
| Service principal verification | Passed |
| API permissions and consent | Passed |
| Client secret authentication | Passed |
| Microsoft Graph user retrieval | Passed |
| Unauthorized group access test | Completed |
| Service principal monitoring | Completed |
| Certificate generation and registration | Passed |
| Certificate-based authentication | Passed |
| Certificate-based Graph API access | Passed |

## 9. Security Considerations

- Grant only required application permissions.
- Protect client secrets and private keys.
- Monitor service principal sign-ins.
- Establish credential expiration and rotation procedures.
- Remove unused application credentials.
- Prefer managed identities for supported Azure workloads.
- Never commit secrets, private keys or access tokens to GitHub.

Both client secret and certificate credentials are temporarily retained for controlled lab testing.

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

Clear temporary credentials after testing:

```bash
unset CLIENT_SECRET ACCESS_TOKEN TOKEN_RESPONSE
```

## 10. Enterprise Use Cases

- Automated employee onboarding and offboarding.
- Microsoft 365 administration and reporting.
- ERP and HR system integration.
- Departmental access provisioning.
- Secure backend API communication.
- Application identity lifecycle management.

These capabilities establish the authentication foundation for future Microsoft Graph, PowerShell, Azure Logic Apps and ERP integration labs.

## 11. References

- [Application and service principal objects](https://learn.microsoft.com/en-us/entra/identity-platform/app-objects-and-service-principals)
- [OAuth 2.0 client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)
- [Microsoft Graph overview](https://learn.microsoft.com/en-us/graph/overview)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Certificate credentials](https://learn.microsoft.com/en-us/entra/identity-platform/certificate-credentials)
- [MSAL for Python](https://learn.microsoft.com/en-us/entra/msal/python/)
- [Managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

---

**Lab Status:** Completed

**Next Lab:** [Microsoft Graph API](04-microsoft-graph-api.md)

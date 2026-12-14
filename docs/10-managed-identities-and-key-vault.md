# Lab 10 — Managed Identities and Azure Key Vault

## 1. Objective

Implement centralized secret management and identity-based authentication for the enterprise Dolibarr ERP integration platform using Azure Key Vault, Microsoft Entra ID, and Azure Managed Identities.

This lab extends the previous API Management and Logic Apps implementations by reducing hardcoded credentials, implementing least-privilege access, and supporting credential rotation without application configuration changes.

### Key Implementations

- Centralized application secret management.
- System-assigned Managed Identities.
- Secret-level Azure RBAC.
- API Management Key Vault integration.
- Logic Apps dynamic secret retrieval.
- App Service Key Vault references.
- Python and PowerShell integration.
- Subscription key rotation.
- Least-privilege security validation.
- End-to-end ERP integration testing.

## 2. Solution Architecture

The architecture integrates Azure Key Vault with existing ERP applications, API gateways, automation workflows, and external integration scripts.

<!-- Final enterprise architecture diagram
![Enterprise ERP Integration Architecture](../screenshots/integration/lab10-27-enterprise-erp-integration-architecture.png)
-->

### Logical Architecture

```mermaid
flowchart LR
    USER[ERP Users]
    EXT[Python / PowerShell]
    ENTRA[Microsoft Entra ID]
    KV[Azure Key Vault]
    APIM[Azure API Management]
    LOGIC[Azure Logic Apps]
    APP[Azure App Service - Dolibarr ERP]
    DB[Azure Database for MySQL]
    BLOB[Azure Blob Storage]
    PM[Postman]

    USER -->|Interactive Authentication| ENTRA
    USER -->|HTTPS| APP

    EXT -->|Azure User Authentication| ENTRA
    EXT -->|Retrieve Application Credentials| KV
    EXT -->|OAuth Client Credentials| ENTRA
    EXT -->|Bearer Token and Subscription Key| APIM

    PM -->|OAuth Client Credentials| ENTRA
    PM -->|Bearer Token and Subscription Key| APIM

    LOGIC -.->|Managed Identity| ENTRA
    LOGIC -->|Retrieve Subscription Key| KV
    LOGIC -->|Managed Identity Token and Subscription Key| APIM

    APIM -.->|Managed Identity| ENTRA
    APIM -->|Retrieve Backend API Key| KV
    APIM -->|Managed Identity Token and API Key| APP

    APP -.->|Managed Identity| ENTRA
    APP -->|Resolve Authentication Secret| KV
    APP -->|Private Database Connection| DB

    LOGIC -->|Managed Identity - Save Reports| BLOB
```

### Azure Resources

| Resource | Name |
|---|---|
| Resource Group | dolibarr-rg |
| Key Vault | kv-dolibarr-erp |
| API Management | apim-tecero-erp |
| Logic App | logic-dolibarr-erp |
| App Service | dolibarr-application |
| Storage Account | dolibarrerp2026 |
| Blob Container | inventory-reports |
| Protected API Application | Dolibarr-ERP-SSO |
| External Client Application | Dolibarr-API-Client |

## 3. Azure Key Vault Configuration

Created a Standard-tier Azure Key Vault using Azure RBAC as the permission model.

![Key Vault Overview](../screenshots/integration/lab10-01-key-vault-overview.png)

![Key Vault Access Configuration](../screenshots/integration/lab10-02-key-vault-access-configuration.png)

Assigned the administrator the **Key Vault Secrets Officer** role to manage application secrets.

![Administrator Role Assignment](../screenshots/integration/lab10-03-key-vault-administrator-role.png)

### Centralized Application Secrets

| Secret | Purpose |
|---|---|
| dolibarr-api-key | Dolibarr backend REST API authentication |
| logic-app-erp-client | Logic Apps APIM subscription key |
| erp-api-client | External API client subscription key |
| erp-api-lab-secret | External OAuth client secret |
| dolibarr-erp-sso-secret | App Service authentication client secret |

![Centralized Application Secrets](../screenshots/integration/lab10-04-centralized-application-secrets.png)

Application credentials are centrally stored in Azure Key Vault rather than embedded directly in integration scripts and supported application configurations.

## 4. Managed Identities and Least-Privilege Access

System-assigned Managed Identities are used by API Management, Logic Apps, and App Service to authenticate against Azure Key Vault.

![App Service Managed Identity](../screenshots/integration/lab10-05-app-service-managed-identity.png)

Each workload receives the **Key Vault Secrets User** role scoped to its required secret.

| Managed Identity | Authorized Secret | Scope |
|---|---|---|
| API Management | dolibarr-api-key | Secret |
| Logic Apps | logic-app-erp-client | Secret |
| App Service | dolibarr-erp-sso-secret | Secret |

![APIM Key Vault Role Assignment](../screenshots/integration/lab10-06-apim-key-vault-role.png)

![Logic Apps Key Vault Role Assignment](../screenshots/integration/lab10-07-logic-app-key-vault-role.png)

![App Service Key Vault Role Assignment](../screenshots/integration/lab10-08-app-service-key-vault-role.png)

This configuration limits workload access to the credentials required for its operation, provided no broader inherited permissions are assigned.

## 5. API Management Key Vault Integration

Migrated the existing APIM secret named value to an Azure Key Vault-backed named value.

| Parameter | Configuration |
|---|---|
| Named Value | dolibarr-api-key |
| Type | Key Vault |
| Authentication | System-assigned Managed Identity |
| Secret Version | Versionless |

Secret identifier:

```text
https://kv-dolibarr-erp.vault.azure.net/secrets/dolibarr-api-key
```

![APIM Key Vault Named Value](../screenshots/integration/lab10-09-apim-key-vault-named-value.png)

![APIM Key Vault Refresh Status](../screenshots/integration/lab10-10-apim-key-vault-refresh-status.png)

The existing APIM policy continues referencing the same named value.

```xml
<set-header name="DOLAPIKEY" exists-action="override">
    <value>{{dolibarr-api-key}}</value>
</set-header>
```

### Authentication Flow

1. The external client obtains an OAuth access token from Microsoft Entra ID.
2. APIM validates the access token, application role, and subscription key.
3. APIM resolves the backend API key through its Key Vault-backed named value.
4. APIM acquires a Managed Identity access token for the protected ERP application.
5. APIM forwards the request with the backend bearer token and Dolibarr API key.
6. Dolibarr processes the request and returns ERP data.

```mermaid
sequenceDiagram
    participant C as API Client
    participant E as Microsoft Entra ID
    participant A as API Management
    participant K as Azure Key Vault
    participant D as Dolibarr ERP

    Note over A,K: Named value initialization and refresh
    A->>E: Request Key Vault token using Managed Identity
    E-->>A: Key Vault access token
    A->>K: Retrieve dolibarr-api-key
    K-->>A: Backend API key
    A->>A: Cache Key Vault-backed named value

    C->>E: OAuth client credentials
    E-->>C: ERP API access token
    C->>A: Bearer token and subscription key
    A->>A: Validate JWT, application role and subscription
    A->>E: Request backend token using Managed Identity
    E-->>A: ERP backend access token
    A->>D: Bearer token and cached Dolibarr API key
    D-->>A: ERP JSON response
    A-->>C: HTTP 200 OK
```

APIM caches Key Vault-backed named values and periodically refreshes them. Versionless references allow subsequent secret versions to be adopted without changing API policies.

## 6. Logic Apps Key Vault Integration

Updated the existing inventory monitoring workflow to retrieve its APIM subscription key dynamically from Azure Key Vault.

### Retrieve APIM Subscription Key

Added a built-in HTTP action named `Get APIM Subscription Key`.

| Parameter | Configuration |
|---|---|
| Method | GET |
| Authentication | Managed Identity |
| Identity | System-assigned |
| Audience | https://vault.azure.net |
| Secure Inputs | Enabled |
| Secure Outputs | Enabled |

Request URI:

```text
https://kv-dolibarr-erp.vault.azure.net/secrets/logic-app-erp-client?api-version=7.4
```

![Logic Apps Key Vault Configuration](../screenshots/integration/lab10-11-logic-app-key-vault-configuration.png)

Updated the existing ERP HTTP action to retrieve the subscription key dynamically using the following expression:

```text
body('Get_APIM_Subscription_Key')?['value']
```

HTTP header:

```text
Ocp-Apim-Subscription-Key
```

Secure Inputs are enabled on the ERP HTTP action to protect the retrieved subscription key in workflow run history.

![Dynamic Subscription Key](../screenshots/integration/lab10-12-logic-app-dynamic-subscription-key.png)

![Updated Logic Apps Workflow](../screenshots/integration/lab10-13-logic-app-key-vault-workflow.png)

### Authentication Flow

```mermaid
sequenceDiagram
    participant L as Logic Apps
    participant E as Microsoft Entra ID
    participant K as Azure Key Vault
    participant A as API Management
    participant D as Dolibarr ERP
    participant B as Blob Storage

    L->>E: Request Key Vault token using Managed Identity
    E-->>L: Key Vault access token
    L->>K: Retrieve APIM subscription key
    K-->>L: Latest secret value

    L->>E: Request ERP API access token
    E-->>L: Access token with ERP.API.Access
    L->>A: GET products with token and subscription key
    A->>D: Authenticated backend request
    D-->>A: ERP product data
    A-->>L: JSON response

    L->>L: Parse and transform ERP data
    L->>L: Evaluate inventory levels

    alt Low stock detected
        L->>L: Calculate replenishment requirements
        L->>L: Generate HTML inventory report
        L->>E: Request Storage access token
        E-->>L: Storage access token
        L->>B: Upload HTML report
        B-->>L: HTTP 201 Created
    else Stock sufficient
        L->>L: Return stock sufficient result
    end
```

The subscription key is retrieved during each workflow execution, allowing new secret versions to be used without modifying the workflow.

## 7. App Service Key Vault Integration

Migrated the Microsoft Entra authentication client secret from the App Service environment variable to Azure Key Vault.

Existing environment variable:

```text
MICROSOFT_PROVIDER_AUTHENTICATION_SECRET
```

Updated value:

```text
@Microsoft.KeyVault(SecretUri=https://kv-dolibarr-erp.vault.azure.net/secrets/dolibarr-erp-sso-secret)
```

![App Service Key Vault Reference Resolution](../screenshots/integration/lab10-14-app-service-key-vault-reference-resolution.png)

![Easy Auth Secret Configuration](../screenshots/integration/lab10-15-easy-auth-secret-configuration.png)

### Authentication Flow

```mermaid
sequenceDiagram
    participant U as ERP User
    participant A as Azure App Service
    participant E as Microsoft Entra ID
    participant K as Azure Key Vault
    participant D as Dolibarr ERP

    Note over A,K: Key Vault reference resolution
    A->>E: Request Key Vault token using Managed Identity
    E-->>A: Key Vault access token
    A->>K: Retrieve authentication client secret
    K-->>A: Client secret
    A->>A: Resolve authentication configuration

    U->>A: Access ERP application
    A-->>U: Redirect to Microsoft Entra ID
    U->>E: Interactive user authentication
    E-->>U: Authorization code redirect
    U->>A: Return authorization code
    A->>E: Exchange code using application credentials
    E-->>A: Authentication tokens
    A->>A: Validate identity and establish session
    A->>D: Allow authorized application access
    D-->>U: Dolibarr login page
```

The existing Microsoft Entra application registration remains unchanged.

App Service caches Key Vault references and normally refreshes them within 24 hours. An application configuration change or explicit reference refresh can trigger earlier retrieval.

App Service Authentication protects access to the application, while Dolibarr retains its native application-level authentication.

## 8. External Application Integration

External integration scripts retrieve application credentials from Azure Key Vault at runtime instead of storing secret values in source code.

The local execution environment uses an authenticated Azure user identity to access Key Vault, followed by OAuth client credentials authentication to access the ERP API.

### 8.1 Azure CLI Secret Retrieval

Authenticate with Azure CLI:

```bash
az login
```

Set the Key Vault name:

```bash
export KEY_VAULT_NAME="kv-dolibarr-erp"
```

Retrieve the OAuth client secret:

```bash
ERP_CLIENT_SECRET=$(az keyvault secret show \
  --vault-name "$KEY_VAULT_NAME" \
  --name erp-api-lab-secret \
  --query value -o tsv)
```

Retrieve the APIM subscription key:

```bash
APIM_SUBSCRIPTION_KEY=$(az keyvault secret show \
  --vault-name "$KEY_VAULT_NAME" \
  --name erp-api-client \
  --query value -o tsv)
```

Validate secret retrieval without displaying credentials:

```bash
[[ -n "$ERP_CLIENT_SECRET" ]] && \
  echo "ERP client secret retrieved successfully"

[[ -n "$APIM_SUBSCRIPTION_KEY" ]] && \
  echo "APIM subscription key retrieved successfully"
```

![Azure CLI Key Vault Secret Retrieval](../screenshots/integration/lab10-16-azure-cli-key-vault-secret-retrieval.png)

Remove temporary shell variables after testing:

```bash
unset ERP_CLIENT_SECRET APIM_SUBSCRIPTION_KEY
```

### 8.2 Python Integration

**Script:** [keyvault-erp-integration.py](../scripts/python/keyvault-erp-integration.py)

Required Python dependencies:

- azure-identity
- azure-keyvault-secrets
- requests

Prepare the Python environment from the repository root:

```bash
python3 -m venv .venv

source .venv/bin/activate

pip install -r scripts/python/requirements.txt
```

Authenticate with Azure CLI:

```bash
az login
```

Execute the integration script:

```bash
python scripts/python/keyvault-erp-integration.py
```

### Python Authentication Flow

```mermaid
sequenceDiagram
    participant U as Administrator
    participant C as Azure CLI
    participant P as Python Script
    participant E as Microsoft Entra ID
    participant K as Azure Key Vault
    participant A as API Management
    participant D as Dolibarr ERP

    rect rgb(220, 235, 250)
        Note over U,K: Stage 1 - User-based Key Vault authentication
        U->>C: az login
        C->>E: Interactive user authentication
        E-->>C: Authenticated Azure session
        U->>P: Execute Python script
        P->>C: AzureCliCredential
        C->>E: Request Key Vault access token
        E-->>C: User access token
        C-->>P: Key Vault access token
        P->>K: SecretClient.get_secret
        K-->>P: OAuth client secret and APIM key
    end

    rect rgb(220, 245, 225)
        Note over P,A: Stage 2 - Application authentication
        P->>E: OAuth 2.0 client credentials request
        E-->>P: ERP API bearer token
        P->>A: GET products with bearer token and subscription key
        A->>A: Validate JWT and subscription
        A->>D: Authenticated backend request
        D-->>A: ERP product data
        A-->>P: HTTP 200 and JSON response
        P-->>U: Product inventory output
    end
```

The Python script uses `AzureCliCredential` and `SecretClient` to retrieve application credentials from Key Vault.

It then authenticates as the registered `Dolibarr-API-Client` application using the OAuth 2.0 client credentials flow.

### OAuth Configuration

| Parameter | Value |
|---|---|
| Grant Type | client_credentials |
| Client Application | Dolibarr-API-Client |
| Application Role | ERP.API.Access |
| Client Secret Source | Azure Key Vault |
| Subscription Key Source | Azure Key Vault |
| Token Endpoint | Microsoft Entra ID v2.0 |
| API Endpoint | APIM /erp/products |

![Successful Python Key Vault Integration](../screenshots/integration/lab10-17-successful-python-keyvault-integration.png)

### 8.3 PowerShell Integration

**Script:** [keyvault-erp-integration.ps1](../scripts/powershell/keyvault-erp-integration.ps1)

Install the required Azure PowerShell modules:

```powershell
Install-Module Az.Accounts -Scope CurrentUser -Force

Install-Module Az.KeyVault -Scope CurrentUser -Force
```

Authenticate with Azure:

```powershell
Connect-AzAccount -Tenant "2a55acc0-2076-4f92-a25a-66d3770dca5a"
```

Verify the Azure context:

```powershell
Get-AzContext
```

Execute the integration script:

```powershell
./scripts/powershell/keyvault-erp-integration.ps1
```

### PowerShell Authentication Flow

```mermaid
sequenceDiagram
    participant U as Administrator
    participant P as PowerShell Script
    participant E as Microsoft Entra ID
    participant K as Azure Key Vault
    participant A as API Management
    participant D as Dolibarr ERP

    rect rgb(220, 235, 250)
        Note over U,K: Stage 1 - User-based Key Vault authentication
        U->>E: Connect-AzAccount
        E-->>U: Authenticated Azure PowerShell context
        U->>P: Execute integration script
        P->>P: Get-AzContext
        P->>E: Request Key Vault access token
        E-->>P: User access token
        P->>K: Get-AzKeyVaultSecret
        K-->>P: OAuth client secret and APIM key
    end

    rect rgb(220, 245, 225)
        Note over P,A: Stage 2 - Application authentication
        P->>E: Invoke-RestMethod - OAuth client credentials
        E-->>P: ERP API bearer token
        P->>A: Invoke-WebRequest with token and subscription key
        A->>A: Validate JWT and subscription
        A->>D: Authenticated backend request
        D-->>A: ERP product data
        A-->>P: HTTP 200 and JSON response
        P-->>U: Formatted product inventory
    end
```

The PowerShell script retrieves application credentials using `Get-AzKeyVaultSecret` and uses `Invoke-RestMethod` to acquire an OAuth access token.

`Invoke-WebRequest` sends the authenticated ERP API request through API Management.

![Successful PowerShell Key Vault Integration](../screenshots/integration/lab10-18-successful-powershell-keyvault-integration.png)

### 8.4 Authentication Model Comparison

| Component | Key Vault Authentication | Application Authentication |
|---|---|---|
| Python | AzureCliCredential | OAuth client credentials |
| PowerShell | Azure PowerShell user context | OAuth client credentials |
| Logic Apps | Managed Identity | Managed Identity and APIM subscription key |
| API Management | Managed Identity | Managed Identity and Dolibarr API key |
| App Service | Managed Identity | Entra interactive user authentication |

Python and PowerShell use two distinct identities:

1. The authenticated Azure user retrieves application credentials from Key Vault.
2. The registered external client application authenticates against the protected ERP API.

The local scripts do not use Managed Identity directly. For unattended production execution on supported Azure compute services, Managed Identity can replace interactive user authentication where appropriate.

### 8.5 Postman Integration

The existing Postman collection remains available for API testing using OAuth client credentials and an APIM subscription key.

The corresponding credentials are centrally stored in Azure Key Vault. However, native Postman Key Vault integration was deferred due to subscription limitations.

Postman continues using locally configured credentials and requires manual updates when those credentials are rotated.

## 9. Secret Rotation

Validated credential rotation using the dedicated Logic Apps APIM subscription.

### Rotation Procedure

1. Retrieve the secondary subscription key from API Management.
2. Create a new version of `logic-app-erp-client` in Azure Key Vault.
3. Execute the Logic Apps workflow using the new secret version.
4. Confirm successful ERP API access.
5. Regenerate the old primary subscription key.
6. Execute the workflow again to validate continued access.

List secret versions without displaying secret values:

```bash
az keyvault secret list-versions \
  --vault-name kv-dolibarr-erp \
  --name logic-app-erp-client \
  --query "[].{Version:id,Enabled:attributes.enabled,Created:attributes.created}" \
  -o table
```

![Key Vault Secret Versioning](../screenshots/integration/lab10-19-key-vault-secret-versioning.png)

![APIM Primary Key Regeneration](../screenshots/integration/lab10-20-apim-primary-key-regeneration.png)

![Successful Secret Rotation](../screenshots/integration/lab10-21-successful-secret-rotation.png)

### Secret Rotation Flow

```mermaid
flowchart TD
    A[Existing Primary Subscription Key]
    B[Retrieve Secondary Subscription Key]
    C[Create New Key Vault Secret Version]
    D[Execute Logic Apps Workflow]
    E{ERP API Successful?}
    F[Regenerate Old Primary Key]
    G[Execute Workflow Again]
    H[Successful Credential Rotation]
    I[Investigate or Restore Previous Secret]

    A --> B --> C --> D --> E
    E -->|Yes| F --> G --> H
    E -->|No| I
```

The Logic Apps workflow retrieves the latest secret version automatically without requiring workflow configuration changes.

Before regenerating a subscription key, all consumers of the old key must be identified and migrated.

## 10. Least-Privilege Security Validation

Performed a negative access test using the Logic Apps Managed Identity.

The identity is authorized to retrieve `logic-app-erp-client` but is not authorized to retrieve `dolibarr-api-key`.

### Unauthorized Secret Request

Added a temporary HTTP action in a parallel branch of the Logic Apps workflow.

```http
GET https://kv-dolibarr-erp.vault.azure.net/secrets/dolibarr-api-key?api-version=7.4
```

Authentication configuration:

| Parameter | Value |
|---|---|
| Authentication | Managed Identity |
| Identity | System-assigned |
| Audience | https://vault.azure.net |
| Secure Inputs | Enabled |
| Secure Outputs | Enabled |

![Unauthorized Secret Access Configuration](../screenshots/integration/lab10-22-unauthorized-secret-access-configuration.png)

### Expected Access Permissions

| Key Vault Secret | Logic Apps Access |
|---|---|
| logic-app-erp-client | Allowed |
| dolibarr-api-key | Denied |
| erp-api-client | Denied |
| erp-api-lab-secret | Denied |
| dolibarr-erp-sso-secret | Denied |

### Security Test Results

| Test | Result |
|---|---|
| Retrieve authorized subscription key | HTTP 200 OK |
| Retrieve unauthorized Dolibarr API key | HTTP 403 Forbidden |

![Key Vault Unauthorized Access Denied](../screenshots/integration/lab10-23-key-vault-access-denied.png.png)

The temporary test action was removed after validation to restore the original inventory workflow.

This test demonstrates secret-level Azure RBAC, least-privilege authorization, and unauthorized credential access prevention between independent Azure workloads.

## 11. Final End-to-End Validation

### 11.1 App Service Authentication

Validated Microsoft Entra authentication for the protected Dolibarr ERP application using the Key Vault-backed authentication secret.

![Successful Key Vault App Service Authentication](../screenshots/integration/lab10-24-successful-keyvault-app-service-authentication.png)

### 11.2 API Management Integration

Validated ERP API access through the existing Postman collection.

```http
GET https://apim-tecero-erp.azure-api.net/erp/products
```

Expected response:

```text
HTTP 200 OK
```

![Successful Key Vault APIM Integration](../screenshots/integration/lab10-25-successful-keyvault-apim-integration.png)

### 11.3 Automated Inventory Workflow

Validated the complete inventory monitoring workflow, including:

- Dynamic APIM subscription key retrieval.
- Managed Identity authentication.
- ERP API data retrieval.
- Low-stock detection.
- Replenishment calculation.
- HTML report generation.
- Azure Blob Storage upload.

Inventory validation scenario:

| Parameter | Value |
|---|---:|
| Product | Dell Latitude 5450 Business Laptop |
| Product Code | IT-LAP-001 |
| Physical Stock | 7 |
| Alert Threshold | 8 |
| Desired Stock | 10 |
| Unit Cost | $850 |
| Recommended Purchase Quantity | 3 |
| Estimated Purchase Cost | $2,550 |

![Successful End-to-End ERP Workflow](../screenshots/integration/lab10-26-successful-end-to-end-erp-workflow.png)

### 11.4 Validation Summary

| Test | Expected Outcome |
|---|---|
| Azure CLI secret retrieval | Successful |
| Python ERP integration | HTTP 200 |
| PowerShell ERP integration | HTTP 200 |
| Logic Apps secret rotation | Successful |
| Unauthorized secret retrieval | HTTP 403 |
| App Service authentication | Successful |
| APIM backend integration | HTTP 200 |
| Automated inventory workflow | Successful |
| Inventory report storage | HTTP 201 |

## 12. Troubleshooting

### 12.1 Azure PowerShell Authentication on macOS

An interactive authentication error was encountered when connecting to Azure PowerShell on macOS.

```text
InteractiveBrowserCredential authentication failed:
Interactive requests with mac broker enabled must
be executed on the main thread on macOS.
```

Disable broker-based authentication where supported:

```powershell
Update-AzConfig -EnableLoginByWam $false -Scope CurrentUser
```

Restart PowerShell:

```powershell
exit
```

```bash
pwsh
```

Retry authentication:

```powershell
Connect-AzAccount -Tenant "2a55acc0-2076-4f92-a25a-66d3770dca5a"
```

If the issue persists, inspect the installed module versions:

```powershell
Get-Module Az.Accounts -ListAvailable |
    Select-Object Name, Version
```

An alternative workaround for affected module versions is to install Az.Accounts 5.4.0:

```powershell
Install-Module Az.Accounts `
    -RequiredVersion 5.4.0 `
    -Scope CurrentUser `
    -Force
```

Restart PowerShell and explicitly load the specified version:

```powershell
Import-Module Az.Accounts -RequiredVersion 5.4.0
```

Reconnect and verify the Azure context:

```powershell
Connect-AzAccount -Tenant "2a55acc0-2076-4f92-a25a-66d3770dca5a"

Get-AzContext
```

Verify Key Vault access without displaying the secret value:

```powershell
Get-AzKeyVaultSecret `
    -VaultName "kv-dolibarr-erp" `
    -Name "erp-api-lab-secret" |
    Select-Object Name, Enabled, Version
```

The broker configuration is primarily associated with Windows authentication behavior and may not resolve the macOS-specific issue. The module-version workaround may be necessary for affected environments.

These commands are environment setup and troubleshooting procedures and are intentionally excluded from the reusable integration scripts.

### 12.2 Key Vault Access Denied

For unexpected HTTP 403 responses, verify:

- Managed Identity configuration.
- Key Vault Azure RBAC permission model.
- Secret-level role assignment.
- Correct identity and secret scope.
- Key Vault access token audience.
- RBAC propagation time.
- Key Vault network access configuration.

### 12.3 Secret Reference Refresh

Versionless secret references support credential rotation, but retrieval behavior differs between services.

| Service | Refresh Behavior |
|---|---|
| Logic Apps HTTP retrieval | Every workflow execution |
| Python and PowerShell | Every script execution |
| API Management named value | Cached, automatically refreshed within approximately four hours |
| App Service Key Vault reference | Cached, automatically refreshed within approximately 24 hours |
| Postman local credentials | Manual update |

## 13. Security Controls Implemented

| Security Control | Implementation |
|---|---|
| Centralized Secret Management | Azure Key Vault |
| Workload Identity | System-assigned Managed Identities |
| Least-Privilege Authorization | Secret-level Azure RBAC |
| API Authentication | OAuth 2.0 |
| API Authorization | ERP.API.Access application role |
| API Gateway Security | JWT validation and subscription keys |
| Credential Rotation | Key Vault secret versioning |
| Sensitive Workflow Data | Secure Inputs and Secure Outputs |
| Application Authentication | Microsoft Entra ID and App Service Authentication |
| Backend Database Isolation | Private MySQL connectivity |
| Report Storage Authorization | Managed Identity and Storage Blob Data Contributor |
| Source Code Security | No embedded application secret values |

## 14. Future Improvements

The following enhancements are outside the current lab scope:

- Azure Key Vault private endpoints and network isolation.
- Automated secret rotation using Azure Functions or Event Grid.
- Key Vault diagnostic settings and centralized security monitoring.
- Dedicated least-privilege identities for external integration scripts.
- Managed Identity-based unattended script execution.
- Certificate-based ERP client authentication.
- Workload identity federation for CI/CD pipelines.
- Infrastructure provisioning using Terraform.
- Automated credential expiration notifications.
- Native Postman Key Vault integration.

## 15. Conclusion

This lab extends the enterprise ERP integration architecture with centralized credential management, identity-based authentication, and least-privilege access controls.

Azure Key Vault provides a centralized location for application credentials, while Managed Identities reduce the need to distribute credentials between Azure services.

The implementation demonstrates secure API integration, dynamic secret retrieval, credential rotation, unauthorized access prevention, and reusable Python and PowerShell automation.

Together with the previous labs, this solution demonstrates an enterprise-oriented Microsoft Azure integration platform covering identity management, application authentication, API security, business process automation, and centralized secret management.

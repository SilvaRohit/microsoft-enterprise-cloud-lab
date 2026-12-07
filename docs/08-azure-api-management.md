# Lab 08 — Secure ERP Integration with Azure API Management

## 1. Overview

This lab demonstrates how to securely integrate an enterprise business application with external systems using Azure API Management (APIM), Microsoft Entra ID, OAuth 2.0 and Managed Identity.

The existing Dolibarr ERP application hosted on Azure App Service is used as the backend system.

The objective is to provide controlled API access without exposing backend credentials to external applications.

### Technologies Used

- Azure API Management
- Microsoft Entra ID
- OAuth 2.0 Client Credentials
- Azure Managed Identity
- Azure App Service Authentication (Easy Auth)
- Dolibarr REST API
- Azure Database for MySQL Flexible Server
- Microsoft Graph PowerShell
- Azure Monitor

## 2. Solution Architecture

## 2. Solution Architecture

```mermaid
flowchart TD
    Client["External Application / API Consumer"]
    Entra["Microsoft Entra ID<br/>OAuth 2.0 and Application Roles"]

    Client <-->|Client Credentials / Access Token| Entra

    subgraph APIM["Azure API Management"]
        Gateway["API Gateway"]
        JWT["JWT and Application Role Validation"]
        Subscription["Subscription Key Validation"]
        Rate["Rate Limiting"]
        MI["System-Assigned Managed Identity"]
        Secret["Secret Named Value<br/>Dolibarr API Key"]

        Gateway --> Subscription
        Subscription --> JWT
        JWT --> Rate
        Rate --> MI
        MI --> Secret
    end

    Client -->|Bearer Token + Subscription Key| Gateway
    MI <-->|Backend Access Token| Entra

    subgraph AppService["Azure App Service"]
        Auth["Easy Auth<br/>Allowed Client Applications"]
        ERP["Dolibarr ERP REST API"]
        Auth --> ERP
    end

    Secret -->|Managed Identity Token + API Key| Auth
    Client -.->|Direct Backend Access Restricted| Auth

    Employee["Authorized Employee"]
    Employee <-->|Interactive Authentication| Entra
    Employee -->|Browser Access| Auth

    subgraph VNet["Azure Virtual Network - 10.0.0.0/16"]
        Integration["App Service Integration Subnet<br/>10.0.1.0/27"]
        DB["Azure MySQL Flexible Server<br/>Private Subnet - 10.0.2.0/27"]
        Integration --> DB
    end

    ERP --> Integration

    Monitor["Azure Monitor<br/>Requests, Response Codes, Latency"]
    Gateway -.-> Monitor
```

![Secure ERP API Integration Architecture](../diagrams/integration/lab08-secure-erp-api-integration.png)

### Authentication and Request Flow

1. The external application requests an OAuth access token from Microsoft Entra ID.
2. Entra ID issues an access token containing the `ERP.API.Access` application role.
3. The external application sends the access token and subscription key to APIM.
4. APIM validates the JWT, application role and subscription key.
5. APIM applies rate-limiting policies.
6. APIM obtains a separate backend access token using its system-assigned managed identity.
7. APIM injects the Dolibarr API key from its secret named value.
8. App Service Easy Auth validates the managed identity token.
9. Dolibarr validates the API key and retrieves data from MySQL.
10. APIM returns the API response to the external application.

### Authentication Layers

| Layer | Authentication | Purpose |
|---|---|---|
| External Client → APIM | OAuth 2.0 | Application identity |
| External Client → APIM | Subscription key | API consumer access |
| APIM → App Service | Managed Identity | Backend authentication |
| APIM → Dolibarr | API key | Application-level authorization |

The client does not need access to the backend API key or the managed identity credentials.

## 3. Enable Dolibarr REST API

The REST API and Products/Services modules were enabled in Dolibarr.

![Dolibarr REST API Module](../screenshots/integration/lab08-01-dolibarr-rest-api-module.png)

A dedicated service account named `api.integration` was created with limited product read permissions.

An API key was generated for this account.

![API Service Account](../screenshots/integration/lab08-02-api-service-user.png)

The API Explorer provides available endpoints and supports API testing.

![Dolibarr API Explorer](../screenshots/integration/lab08-03-dolibarr-api-explorer.png)

API Explorer:

```text
https://erp.tecerotech.com/api/index.php/explorer/
```

Product endpoint:

```http
GET /api/index.php/products
```

## 4. App Service Authentication

Azure App Service Authentication was previously enabled in Lab 07.

A direct API request using only the Dolibarr API key was rejected because the request did not contain a valid Entra access token.

![Unauthenticated API Request](../screenshots/integration/lab08-04-unauthenticated-api-request.png)

This demonstrates that App Service Authentication provides an additional security layer before requests reach the ERP application.

## 5. Microsoft Entra Application Integration

Two application registrations were used.

| Application | Purpose |
|---|---|
| Dolibarr-ERP-SSO | Represents the protected ERP application and API |
| Dolibarr-API-Client | Represents the external application consuming the API |

### 5.1 Expose the ERP API

An Application ID URI was configured on the ERP application registration.

An application role was created:

| Setting | Value |
|---|---|
| Display name | ERP API Access |
| Allowed member types | Applications |
| Role value | ERP.API.Access |

![ERP API Application Role](../screenshots/integration/lab08-05-erp-api-app-role.png)

Application roles allow Entra ID to authorize machine-to-machine access without requiring an interactive user login.

### 5.2 Configure the External API Client

The external client was granted the `ERP.API.Access` application permission, followed by administrator consent.

![ERP API Client Permissions](../screenshots/integration/lab08-06-erp-api-client-permissions.png)

The external client was initially added to the App Service allowed client applications for direct integration testing.

![Initial Easy Auth Client Authorization](../screenshots/integration/lab08-06.1-easy-auth-api-client-authorization.png)

This direct access was intended for initial validation before introducing APIM.

### 5.3 OAuth 2.0 Client Credentials

The external application authenticates using its client ID and client secret.

The client credentials grant is suitable for application-to-application integrations where no interactive user is involved.

Required environment variables:

```bash
ERP_TENANT_ID
ERP_CLIENT_ID
ERP_CLIENT_SECRET
ERP_API_SCOPE
```

The API scope follows this format:

```text
api://<ERP-APPLICATION-ID>/.default
```

Request an access token:

```bash
TOKEN_RESPONSE=$(curl -s -X POST \
  "https://login.microsoftonline.com/$ERP_TENANT_ID/oauth2/v2.0/token" \
  --data-urlencode "client_id=$ERP_CLIENT_ID" \
  --data-urlencode "client_secret=$ERP_CLIENT_SECRET" \
  --data-urlencode "scope=$ERP_API_SCOPE" \
  --data-urlencode "grant_type=client_credentials")

export ERP_ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token // empty')

echo "$TOKEN_RESPONSE" | jq 'del(.access_token)'
```

![OAuth Token Response](../screenshots/integration/lab08-07-erp-oauth-token-response.png)

The access token contains important claims:

| Claim | Purpose |
|---|---|
| `iss` | Token issuer |
| `aud` | Intended API audience |
| `azp` | Authorized client application in a v2 token |
| `roles` | Granted application roles |
| `exp` | Token expiration |
| `tid` | Tenant identifier |

### 5.4 Validate Backend Authentication

A valid Entra token with an invalid Dolibarr API key was rejected by the ERP application.

![Invalid Backend API Key](../screenshots/integration/lab08-08.1-invalid-backend-api-key.png)

A request containing both valid credentials successfully reached the ERP API.

```bash
curl -i "$DOLIBARR_URL/api/index.php/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "DOLAPIKEY: $DOLIBARR_API_KEY" \
  -H "Accept: application/json"
```

![Authenticated ERP API Response](../screenshots/integration/lab08-08.2-authenticated-erp-api-response.png)

This confirms that Entra authentication and Dolibarr API authentication are separate security layers.

## 6. Azure API Management Deployment

An Azure API Management instance was deployed to provide a centralized gateway for ERP integrations.

| Resource | Configuration |
|---|---|
| Resource group | dolibarr-rg |
| APIM instance | apim-tecero-erp |
| API name | Dolibarr ERP API |
| API suffix | erp |
| Protocol | HTTPS |
| Subscription required | Yes |

![APIM Service Overview](../screenshots/integration/lab08-09-apim-service-overview.png)

### API Configuration

Backend URL:

```text
https://erp.tecerotech.com/api/index.php
```

Gateway URL:

```text
https://apim-tecero-erp.azure-api.net
```

API operation:

```http
GET /erp/products
```

![APIM Products Operation](../screenshots/integration/lab08-10-apim-products-operation.png)

APIM acts as an intermediary between external applications and the ERP backend, providing centralized authentication, authorization, traffic management and monitoring.

## 7. Managed Identity and Backend Authorization

### 7.1 Enable System-Assigned Managed Identity

A system-assigned managed identity was enabled on the APIM instance.

![APIM Managed Identity](../screenshots/integration/lab08-11-apim-managed-identity.png)

Managed Identity allows APIM to obtain Entra access tokens without storing a client secret for its own backend authentication.

### 7.2 API Subscription

An APIM subscription provides an additional access-control mechanism for API consumers.

![APIM API Subscription](../screenshots/integration/lab08-11.1-apim-api-subscription.png)

Subscription keys identify API subscriptions and support access management and usage control. They do not replace OAuth authentication.

### 7.3 Assign the ERP Application Role

Microsoft Graph PowerShell was used to assign the `ERP.API.Access` application role to the APIM managed identity.

```powershell
$apim = Get-MgServicePrincipal `
  -Filter "displayName eq 'apim-tecero-erp'"

$erp = Get-MgServicePrincipal `
  -Filter "appId eq '<ERP-APPLICATION-ID>'"

$role = $erp.AppRoles |
  Where-Object {$_.Value -eq "ERP.API.Access"}

New-MgServicePrincipalAppRoleAssignment `
  -ServicePrincipalId $apim.Id `
  -PrincipalId $apim.Id `
  -ResourceId $erp.Id `
  -AppRoleId $role.Id
```

Verify the assignment:

```powershell
Get-MgServicePrincipalAppRoleAssignment `
  -ServicePrincipalId $apim.Id |
  Format-Table PrincipalDisplayName, ResourceDisplayName, AppRoleId
```

![APIM ERP API Role Assignment](../screenshots/integration/lab08-12-apim-erp-api-role-assignment.png)

The APIM managed identity's application ID was then added to the App Service allowed client applications.

![APIM Easy Auth Authorization](../screenshots/integration/lab08-13-apim-easy-auth-authorization.png)

APIM can now authenticate to the protected ERP backend using its own identity.

## 8. Backend Credential Management

The Dolibarr API key was stored as an APIM secret named value.

| Setting | Value |
|---|---|
| Name | dolibarr-api-key |
| Type | Secret |

![APIM Secret Named Value](../screenshots/integration/lab08-14-apim-secret-named-value.png)

APIM injects this credential into backend requests.

```xml
<set-header name="DOLAPIKEY" exists-action="override">
    <value>{{dolibarr-api-key}}</value>
</set-header>
```

External applications do not receive or manage the Dolibarr API key.

Azure Key Vault integration is a future enhancement for centralized secret management and rotation.

## 9. APIM Security Policies

The following policies were configured at the API level.

| Policy | Purpose |
|---|---|
| validate-jwt | Validate Entra access tokens |
| Required roles | Enforce ERP.API.Access |
| rate-limit | Restrict excessive requests |
| authentication-managed-identity | Obtain backend access token |
| set-header | Inject backend API credentials |
| Header removal | Remove the subscription key before forwarding |

### Inbound Policy

```xml
<policies>
    <inbound>
        <base />

        <validate-jwt
            header-name="Authorization"
            failed-validation-httpcode="401"
            failed-validation-error-message="Unauthorized"
            require-expiration-time="true"
            require-signed-tokens="true"
            require-scheme="Bearer">

            <openid-config
                url="https://login.microsoftonline.com/<TENANT-ID>/v2.0/.well-known/openid-configuration" />

            <audiences>
                <audience>ERP-APPLICATION-ID</audience>
            </audiences>

            <required-claims>
                <claim name="roles" match="any">
                    <value>ERP.API.Access</value>
                </claim>
            </required-claims>

        </validate-jwt>

        <rate-limit calls="10" renewal-period="60" />

        <authentication-managed-identity
            resource="api://ERP-APPLICATION-ID"
            ignore-error="false" />

        <set-header name="DOLAPIKEY" exists-action="override">
            <value>{{dolibarr-api-key}}</value>
        </set-header>

        <set-header
            name="Ocp-Apim-Subscription-Key"
            exists-action="delete" />

    </inbound>

    <backend>
        <base />
    </backend>

    <outbound>
        <base />
    </outbound>

    <on-error>
        <base />
    </on-error>
</policies>
```

Replace the tenant and ERP application ID placeholders with the actual identifiers before deploying this policy.

![APIM Security Policies](../screenshots/integration/lab08-15-apim-security-policies.png)

The inbound policy validates the external client's identity and then replaces its Authorization header with a managed identity access token for backend authentication.

The external client token and the managed identity token represent two different application identities.

## 10. API Security Testing

### 10.1 Successful API Request

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
```

Expected result: `200 OK`

![Successful APIM API Response](../screenshots/integration/lab08-16-successful-apim-api-response.png)

### 10.2 Missing JWT

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
```

Expected result: `401 Unauthorized`

![Missing JWT Test](../screenshots/integration/lab08-17-apim-missing-jwt.png)

### 10.3 Missing Subscription Key

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN"
```

Expected result: `401 Unauthorized`

![Missing Subscription Key Test](../screenshots/integration/lab08-18-apim-missing-subscription-key.png)

### 10.4 Rate Limiting

The API was configured to allow approximately 10 requests per 60 seconds per subscription.

```bash
for i in {1..15}; do
  echo -n "Request $i: "
  curl -s -o /dev/null -w "HTTP %{http_code}\n" \
    "$APIM_URL/erp/products" \
    -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
    -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
done
```

Expected result: `429 Too Many Requests` after exceeding the configured limit.

![APIM Rate Limiting](../screenshots/integration/lab08-19-apim-rate-limiting.png)

## 11. Prevent Direct Backend Access

After validating the APIM integration, the external API client was removed from the App Service allowed client applications.

The intended final configuration retains:

- Dolibarr ERP SSO application
- APIM system-assigned managed identity

![Backend Client Restriction](../screenshots/integration/lab08-20-backend-client-restriction.png)

### Direct Backend Access Test

```bash
curl -i "$DOLIBARR_URL/api/index.php/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "DOLAPIKEY: $DOLIBARR_API_KEY"
```

Expected result: `403 Forbidden`

![Direct Backend Access Denied](../screenshots/integration/lab08-21-direct-backend-access-denied.png)

### Secured Gateway Access Test

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
```

Expected result: `200 OK`

![Secured Gateway Access](../screenshots/integration/lab08-22-secured-gateway-access.png)

The intended security outcome is to prevent the external API client from bypassing APIM while maintaining authorized employee access to the ERP application.

This is identity-based access restriction rather than private network isolation. The App Service endpoint remains publicly reachable over HTTPS.

## 12. Monitoring and Observability

Azure Monitor was used to review API traffic, response codes and performance.

### Request Metrics

Monitor the total number of API requests.

![APIM Request Metrics](../screenshots/integration/lab08-23-apim-request-metrics.png)

### Response Code Metrics

Monitor successful, unauthorized and rate-limited requests.

![APIM Response Code Metrics](../screenshots/integration/lab08-24-apim-response-code-metrics.png)

### Performance Metrics

Monitor gateway request duration and backend response duration where available.

![APIM Performance Metrics](../screenshots/integration/lab08-25-apim-performance-metrics.png)

These metrics help identify authentication failures, excessive API consumption and backend performance issues.

## 13. Troubleshooting and Lessons Learned

| Issue | Root Cause / Resolution |
|---|---|
| HTTP 301 | HTTP redirected to HTTPS. Use HTTPS directly. |
| HTTP 401 from Easy Auth | Missing or invalid Entra access token. |
| HTTP 403 from Easy Auth | Client application authorization required investigation. |
| HTTP 401 from Dolibarr | Backend API key was not saved correctly. |
| HTTP 404 from APIM | Verify gateway URL, API suffix and operation path. |
| HTTP 401 from APIM | JWT audience or OpenID configuration mismatch, or expired token. |
| HTTP 429 | Configured rate limit exceeded. |

During JWT troubleshooting, the access token was identified as a version 2.0 token with the ERP application ID as its audience.

The APIM policy was updated to use the v2.0 OpenID configuration endpoint and the correct audience.

This highlights the importance of validating actual token claims rather than assuming the token format.

## 14. End-to-End Business Integration Demo

A product can be created in Dolibarr and retrieved through the secured API gateway.

```bash
curl -fsS "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY" |
  jq '.[] | {id, ref, label, price}'
```

Example response:

```json
{
  "id": "1",
  "ref": "DEMO-001",
  "label": "Enterprise Laptop",
  "price": "1200.00000000"
}
```

This demonstrates a practical business integration where an external application retrieves ERP product information without directly managing backend credentials.

## 15. Future Improvements

- Integrate APIM secret named values with Azure Key Vault.
- Automate infrastructure deployment using Terraform.
- Implement business workflows using Azure Logic Apps.
- Strengthen backend isolation using private networking where supported.
- Separate frontend and backend API audiences and enforce explicit client identity restrictions.
- Implement centralized logging, alerting and API lifecycle management.

## 16. Conclusion

This lab demonstrates how Azure API Management and Microsoft Entra ID can be integrated with an existing enterprise ERP application.

The solution combines OAuth authentication, application roles, managed identity, subscription-based access control, backend credential management, rate limiting and monitoring.

The architecture provides a foundation for secure integrations between ERP systems, internal business applications and external cloud services.
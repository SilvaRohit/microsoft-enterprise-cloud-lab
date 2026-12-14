# Lab 07 — Secure ERP Integration with Azure API Management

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

The following architecture diagram illustrates the complete
enterprise ERP integration solution implemented in this lab.

![Enterprise ERP Integration Architecture](../screenshots/integration/lab07-30-enterprise-erp-integration-architecture.png)

### Logical Request Flow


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

![Dolibarr REST API Module](../screenshots/integration/lab07-01-dolibarr-rest-api-module.png)

A dedicated service account named `api.integration` was created with limited product read permissions.

An API key was generated for this account.

![API Service Account](../screenshots/integration/lab07-02-api-service-user.png)

The API Explorer provides available endpoints and supports API testing.

![Dolibarr API Explorer](../screenshots/integration/lab07-03-dolibarr-api-explorer.png)

API Explorer:

```text
https://erp.tecerotech.com/api/index.php/explorer/
```

Product endpoint:

```http
GET /api/index.php/products
```

## 4. App Service Authentication

Azure App Service Authentication was previously enabled in Lab 06.

A direct API request using only the Dolibarr API key was rejected because the request did not contain a valid Entra access token.

![Unauthenticated API Request](../screenshots/integration/lab07-04-unauthenticated-api-request.png)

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

![ERP API Application Role](../screenshots/integration/lab07-05-erp-api-app-role.png)

Application roles allow Entra ID to authorize machine-to-machine access without requiring an interactive user login.

### 5.2 Configure the External API Client

The external client was granted the `ERP.API.Access` application permission, followed by administrator consent.

![ERP API Client Permissions](../screenshots/integration/lab07-06-erp-api-client-permissions.png)

The external client was initially added to the App Service allowed client applications for direct integration testing.

![Initial Easy Auth Client Authorization](../screenshots/integration/lab07-06.1-easy-auth-api-client-authorization.png)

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

![OAuth Token Response](../screenshots/integration/lab07-07-erp-oauth-token-response.png)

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

![Invalid Backend API Key](../screenshots/integration/lab07-08.1-invalid-backend-api-key.png)

A request containing both valid credentials successfully reached the ERP API.

```bash
curl -i "$DOLIBARR_URL/api/index.php/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "DOLAPIKEY: $DOLIBARR_API_KEY" \
  -H "Accept: application/json"
```

![Authenticated ERP API Response](../screenshots/integration/lab07-08.2-authenticated-erp-api-response.png)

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

![APIM Service Overview](../screenshots/integration/lab07-09-apim-service-overview.png)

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

![APIM Products Operation](../screenshots/integration/lab07-10-apim-products-operation.png)

APIM acts as an intermediary between external applications and the ERP backend, providing centralized authentication, authorization, traffic management and monitoring.

## 7. Managed Identity and Backend Authorization

### 7.1 Enable System-Assigned Managed Identity

A system-assigned managed identity was enabled on the APIM instance.

![APIM Managed Identity](../screenshots/integration/lab07-11-apim-managed-identity.png)

Managed Identity allows APIM to obtain Entra access tokens without storing a client secret for its own backend authentication.

### 7.2 API Subscription

An APIM subscription provides an additional access-control mechanism for API consumers.

![APIM API Subscription](../screenshots/integration/lab07-11.1-apim-api-subscription.png)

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

![APIM ERP API Role Assignment](../screenshots/integration/lab07-12-apim-erp-api-role-assignment.png)

The APIM managed identity's application ID was then added to the App Service allowed client applications.

![APIM Easy Auth Authorization](../screenshots/integration/lab07-13-apim-easy-auth-authorization.png)

APIM can now authenticate to the protected ERP backend using its own identity.

## 8. Backend Credential Management

The Dolibarr API key was stored as an APIM secret named value.

| Setting | Value |
|---|---|
| Name | dolibarr-api-key |
| Type | Secret |

![APIM Secret Named Value](../screenshots/integration/lab07-14-apim-secret-named-value.png)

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

![APIM Security Policies](../screenshots/integration/lab07-15-apim-security-policies.png)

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

![Successful APIM API Response](../screenshots/integration/lab07-16-successful-apim-api-response.png)

### 10.2 Missing JWT

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
```

Expected result: `401 Unauthorized`

![Missing JWT Test](../screenshots/integration/lab07-17-apim-missing-jwt.png)

### 10.3 Missing Subscription Key

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN"
```

Expected result: `401 Unauthorized`

![Missing Subscription Key Test](../screenshots/integration/lab07-18-apim-missing-subscription-key.png)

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

![APIM Rate Limiting](../screenshots/integration/lab07-19-apim-rate-limiting.png)

## 11. Prevent Direct Backend Access

After validating the APIM integration, the external API client was removed from the App Service allowed client applications.

The intended final configuration retains:

- Dolibarr ERP SSO application
- APIM system-assigned managed identity

![Backend Client Restriction](../screenshots/integration/lab07-20-backend-client-restriction.png)

### Direct Backend Access Test

```bash
curl -i "$DOLIBARR_URL/api/index.php/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "DOLAPIKEY: $DOLIBARR_API_KEY"
```

Expected result: `403 Forbidden`

![Direct Backend Access Denied](../screenshots/integration/lab07-21-direct-backend-access-denied.png)

### Secured Gateway Access Test

```bash
curl -i "$APIM_URL/erp/products" \
  -H "Authorization: Bearer $ERP_ACCESS_TOKEN" \
  -H "Ocp-Apim-Subscription-Key: $APIM_KEY"
```

Expected result: `200 OK`

![Secured Gateway Access](../screenshots/integration/lab07-22-secured-gateway-access.png)

The intended security outcome is to prevent the external API client from bypassing APIM while maintaining authorized employee access to the ERP application.

This is identity-based access restriction rather than private network isolation. The App Service endpoint remains publicly reachable over HTTPS.

## 12. Monitoring and Observability

Azure Monitor was used to review API traffic, response codes and performance.

### Request Metrics

Monitor the total number of API requests.

![APIM Request Metrics](../screenshots/integration/lab07-23-apim-request-metrics.png)

### Response Code Metrics

Monitor successful, unauthorized and rate-limited requests.

![APIM Response Code Metrics](../screenshots/integration/lab07-24-apim-response-code-metrics.png)

### Performance Metrics

Monitor gateway request duration and backend response duration where available.

![APIM Performance Metrics](../screenshots/integration/lab07-25-apim-performance-metrics.png)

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

## 14. End-to-End ERP Business Integration

The integration was extended beyond product retrieval to support a complete ERP business workflow covering procurement, inventory, sales, invoicing and payments.

A sample IT equipment distribution business was configured in Dolibarr to demonstrate practical enterprise application integration.

### 14.1 Business Scenario

| Entity | Details |
|---|---|
| Company | Tecero Tech |
| Vendor | IT Distribution Co., Ltd. |
| Customer | Apex Business Solutions Co., Ltd. |
| Product | Dell Latitude 5450 Business Laptop |
| Product reference | IT-LAP-001 |
| Warehouse | Bangkok Main Warehouse |
| Unit purchase price | USD 850 |
| Unit selling price | USD 1,200 |
| Purchased quantity | 10 |
| Sold quantity | 3 |

### 14.2 Business Process Flow

```mermaid
flowchart TD
    Vendor["Vendor"]
    PO["Purchase Order"]
    Reception["Product Reception"]
    Stock["Warehouse / Inventory"]
    VI["Vendor Invoice"]
    VP["Vendor Payment"]

    Vendor --> PO
    PO --> Reception
    Reception --> Stock
    PO --> VI
    VI --> VP

    Customer["Customer"]
    Proposal["Commercial Proposal"]
    SO["Sales Order"]
    Shipment["Shipment"]
    CI["Customer Invoice"]
    CP["Customer Payment"]

    Customer --> Proposal
    Proposal --> SO
    SO --> Shipment
    Stock --> Shipment
    SO --> CI
    CI --> CP

    VP --> Bank["Business Bank Account"]
    CP --> Bank
```

The business scenario covers two primary ERP processes:

**Procure-to-Pay**

- Vendor and product management.
- Purchase order creation.
- Product reception and inventory management.
- Vendor invoice processing.
- Vendor payment recording.

**Order-to-Cash**

- Customer and contact management.
- Commercial proposal creation.
- Sales order processing.
- Product shipment.
- Customer invoice generation.
- Customer payment recording.

### 14.3 Business Transaction Summary

The following values represent the expected financial and inventory results of the demonstration scenario.

| Business metric | Value |
|---|---:|
| Total procurement cost | USD 8,500 |
| Sales revenue | USD 3,600 |
| Cost of goods sold | USD 2,550 |
| Gross profit | USD 1,050 |
| Gross profit margin | 29.17% |
| Remaining inventory | 7 units |
| Remaining inventory value | USD 5,950 |
| Opening bank balance | USD 20,000 |
| Expected closing bank balance | USD 15,100 |

The business records provide meaningful sample data for external application integration and API testing.

### 14.4 Expanded API Operations

The existing Azure API Management gateway was extended to expose ten read-only ERP API operations.

| Operation | Method | Gateway endpoint |
|---|---|---|
| Get Products | GET | /erp/products |
| Get Customers and Vendors | GET | /erp/thirdparties |
| Get Contacts | GET | /erp/contacts |
| Get Commercial Proposals | GET | /erp/proposals |
| Get Sales Orders | GET | /erp/orders |
| Get Customer Invoices | GET | /erp/invoices |
| Get Warehouses | GET | /erp/warehouses |
| Get Shipments | GET | /erp/shipments |
| Get Vendor Orders | GET | /erp/supplierorders |
| Get Vendor Invoices | GET | /erp/supplierinvoices |

The existing `api.integration` service account was extended with the required read permissions for the relevant ERP modules.

All operations reuse the existing API-level security configuration:

- OAuth 2.0 JWT validation.
- Application role authorization.
- Subscription key validation.
- Rate limiting.
- Managed identity authentication.
- Backend API key injection.

No additional API gateway, application registration or managed identity was required.

![Expanded ERP API Operations](../screenshots/integration/lab07-26-apim-erp-api-operations.png)

### 14.5 Postman Integration

Postman was configured as an external API consumer to validate the secured ERP integration using OAuth 2.0 Client Credentials.

**Collection:** Dolibarr ERP API Integration

#### Collection Variables

| Variable | Purpose |
|---|---|
| base_url | Azure API Management gateway URL |
| tenant_id | Microsoft Entra tenant identifier |
| client_id | External API client application identifier |
| client_secret | External application credential |
| subscription_key | APIM subscription credential |
| scope | ERP API application resource scope |

Sensitive credentials were stored using Postman Vault references.

![Postman OAuth Configuration Variables](../screenshots/integration/lab07-27-postman-oauth-configuration.png)

#### OAuth 2.0 Configuration

| Setting | Value |
|---|---|
| Authorization type | OAuth 2.0 |
| Grant type | Client Credentials |
| Token endpoint | Microsoft Entra ID v2.0 |
| Scope | api://ERP-APPLICATION-ID/.default |
| Client authentication | Send client credentials in body |
| Authorization header | Bearer access token |

Access token endpoint:

```text
https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token
```

The `/.default` scope is required for the client credentials grant and requests the application permissions previously granted to the external API client.

#### API Request Configuration

Gateway URL:

```text
https://apim-tecero-erp.azure-api.net
```

Example request:

```http
GET /erp/proposals
Authorization: Bearer <ACCESS-TOKEN>
Ocp-Apim-Subscription-Key: <SUBSCRIPTION-KEY>
Accept: application/json
```

Postman authenticates to Microsoft Entra ID and obtains an OAuth access token before submitting requests to APIM.

APIM validates the external application credentials and handles backend authentication independently.

The external application does not require access to the Dolibarr API key.

### 14.6 API Testing Results

The ERP business workflow was tested through Postman using the existing secured API gateway.

The following screenshot demonstrates a successful commercial proposal API response.

![Successful ERP API Response in Postman](../screenshots/integration/lab07-28-postman-successful-erp-api-response.png)

| Test | Observed result |
|---|---|
| API endpoint | GET /erp/proposals |
| HTTP response | 200 OK |
| Response format | JSON |
| Response duration | 432 ms |
| Response size | 2.2 KB |
| Proposal reference | PR2612-0001 |
| Proposal total | USD 3,600 |

Product and third-party retrieval were also successfully tested through Postman.

The expanded operations allow external applications to retrieve business information across procurement, inventory, sales and finance through a centralized API gateway.

### 14.7 Performance Monitoring

Azure Monitor was used to review API gateway and backend request performance following the ERP integration tests.

![ERP API Performance Monitoring](../screenshots/integration/lab07-29-apim-erp-performance-monitoring.png)

| Metric | Observed average |
|---|---:|
| Backend request duration | 507.27 ms |
| Overall gateway request duration | 554.70 ms |
| Difference between average durations | 47.43 ms |

These measurements were collected during a one-hour monitoring window in the lab environment.

The difference between the average durations provides an approximate indication of additional gateway processing time. It is not a formal performance benchmark or a measurement of maximum production capacity.

### 14.8 Additional Troubleshooting

| Issue | Resolution |
|---|---|
| AADSTS1002012: Invalid scope | Append `/.default` to the ERP application ID URI when using Client Credentials. |
| HTTP 404 | Configure the corresponding API operation and verify the gateway path. |
| Missing ERP data access | Enable the relevant Dolibarr module and service account permissions. |
| Direct browser API access rejected | Supply the required API authentication credentials through an authorized API client. |
| Expired access token | Request a new OAuth access token from Microsoft Entra ID. |

### 14.9 Business Integration Outcome

The completed integration demonstrates how an existing ERP application can expose business data securely to external systems without distributing backend credentials.

Potential integration use cases include:

- Inventory and warehouse management applications.
- Customer relationship management systems.
- Procurement and supplier management platforms.
- Financial reporting and business intelligence dashboards.
- Automated business workflows.
- External enterprise applications.

The current implementation exposes read-only business operations. Write operations require additional authorization controls and service account permissions.

## 15. Future Improvements

- Integrate APIM secret named values with Azure Key Vault.
- Implement separate read and write application roles.
- Introduce automated API regression testing.
- Implement business process automation using Azure Logic Apps.
- Integrate ERP data with business intelligence and reporting platforms.
- Automate infrastructure deployment using Terraform.
- Strengthen backend isolation using private networking.
- Separate frontend and backend API audiences.
- Implement centralized logging, alerting and API lifecycle management.

## 16. Conclusion

This lab demonstrates the secure integration of an enterprise ERP application using Microsoft Azure and Microsoft Entra ID.

The solution combines:

- Azure App Service and private database networking.
- Microsoft Entra ID and OAuth 2.0 Client Credentials.
- Application role-based authorization.
- Azure API Management.
- Managed identity and backend credential management.
- API security policies and rate limiting.
- ERP procurement, inventory, sales and financial workflows.
- REST API testing using cURL and Postman.
- Azure Monitor performance monitoring.

The implementation demonstrates both cloud infrastructure capabilities and practical enterprise business application integration.

It provides a foundation for securely connecting ERP systems with internal applications, external platforms and cloud-based services.
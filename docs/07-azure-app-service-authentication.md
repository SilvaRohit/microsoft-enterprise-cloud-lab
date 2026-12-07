# Lab 07 — Azure App Service Authentication

**Status:** Completed  
**Platform:** Microsoft Azure and Microsoft Entra ID  
**Application:** Dolibarr ERP  
**Authentication Protocol:** OpenID Connect (OIDC)  
**Authentication Method:** Azure App Service Authentication (Easy Auth)

## 1. Overview

This lab demonstrates the integration of an existing enterprise ERP application with Microsoft Entra ID using Azure App Service's built-in authentication capability.

The implementation provides centralized identity-based access protection without modifying the existing application source code.

## 2. Objectives

- Integrate an existing business application with Microsoft Entra ID.
- Configure OpenID Connect authentication using Azure App Service.
- Restrict application access to authorized employees.
- Manage application permissions and administrator consent.
- Validate authorized and unauthorized access.
- Understand platform-level and application-level authentication.

## 3. Architecture

```mermaid
flowchart TD
    U[Employee Browser] --> EA[Azure App Service Authentication]
    EA <-->|OIDC Authentication| IDP[Microsoft Entra ID]
    IDP --> UA{User Assigned?}
    UA -->|No| DENY[Access Denied]
    UA -->|Yes| EA
    EA --> ERP[Dolibarr ERP]
    ERP --> AUTH[Native ERP Authentication]
    AUTH --> DB[(Azure MySQL Flexible Server)]
```

The existing Dolibarr ERP runs as a container on Azure App Service and connects to Azure Database for MySQL Flexible Server through private networking.

## 4. Implementation

### 4.1 App Service Authentication

Microsoft Entra ID was configured as the identity provider for the existing Dolibarr App Service.

| Configuration | Value |
|---|---|
| Identity Provider | Microsoft |
| App Registration | Dolibarr-ERP-SSO |
| Tenant Type | Workforce |
| Account Type | Single Tenant |
| Access Restriction | Require Authentication |
| Unauthenticated Requests | HTTP 302 Redirect |
| Token Store | Enabled |

![App Service Authentication Configuration 1](../screenshots/integration/lab07-01.1-app-service-authentication.png)

![App Service Authentication Configuration 2](../screenshots/integration/lab07-01.2-app-service-authentication.png)

![App Service Authentication Configuration 3](../screenshots/integration/lab07-01.3-app-service-authentication.png)

### 4.2 Application Registration

A dedicated application registration was created for Dolibarr ERP authentication.

This separates interactive application authentication from the Microsoft Graph automation application used in previous labs.

![Application Registration](../screenshots/integration/lab07-02-app-registration.png)

### 4.3 Administrator Consent

During initial authentication, the Finance test user encountered an administrator approval requirement.

The application's requested API permissions were reviewed, and administrator consent was granted through Microsoft Entra ID.

![Administrator Consent](../screenshots/integration/lab07-03-admin-consent.png)

### 4.4 Application Access Assignment

User assignment was enabled to restrict access to authorized employees.

The Finance test user was assigned directly to the enterprise application, while the Procurement test user remained unassigned.

![Enterprise Application Assignment Configuration](../screenshots/integration/lab07-04.1-enterprise-app-assignment.png)

![Enterprise Application User Assignment](../screenshots/integration/lab07-04.2-enterprise-app-assignment.png)

### 4.5 Authorized Access Validation

The Finance test user successfully authenticated through Microsoft Entra ID and reached the Dolibarr ERP application.

![Successful Authentication](../screenshots/integration/lab07-05-successful-authentication.png)

### 4.6 Unauthorized Access Validation

The unassigned Procurement test user was denied access to the enterprise application.

![Unauthorized Access](../screenshots/integration/lab07-06-unauthorized-access.png)

## 5. Authentication and Authorization

The implementation provides two independent authentication layers.

| Layer | Responsibility |
|---|---|
| Microsoft Entra ID | Centralized identity authentication |
| Azure App Service Authentication | Application access protection |
| Dolibarr ERP | Native authentication and internal authorization |

Azure App Service can forward authenticated identity information to the application through HTTP headers, including:

- `X-MS-CLIENT-PRINCIPAL`
- `X-MS-CLIENT-PRINCIPAL-NAME`
- `X-MS-CLIENT-PRINCIPAL-ID`

Dolibarr currently retains its native login mechanism. Full application-level SSO would require additional identity integration and user mapping.

## 6. Validation Results

| Test Scenario | Result |
|---|---|
| Microsoft Entra authentication | Passed |
| Administrator consent | Passed |
| Authorized Finance user access | Passed |
| Unauthorized Procurement user access restriction | Passed |
| Native ERP authentication | Retained |
| Full application-level SSO | Future enhancement |

## 7. Troubleshooting

| Issue | Resolution |
|---|---|
| Administrator approval required | Review API permissions and grant administrator consent |
| User access denied | Verify enterprise application assignment |
| Redirect URI mismatch | Verify application registration redirect URIs |
| Secondary application login | Implement application-level identity federation and user mapping |

## 8. Security and Production Considerations

- Enforce application access assignment.
- Apply least-privilege API permissions.
- Enable MFA and Conditional Access where licensed.
- Monitor application authentication through Entra sign-in logs.
- Maintain secure application credential rotation.
- Configure appropriate authentication for REST API consumers.
- Implement application-level identity mapping to achieve full SSO.

## 9. Lab Outcomes

- Azure App Service Authentication configuration.
- OpenID Connect identity integration.
- Enterprise application access management.
- Administrator consent troubleshooting.
- Authorized and unauthorized access validation.
- Centralized authentication for an existing ERP application.

## 10. References

- [Azure App Service Authentication](https://learn.microsoft.com/en-us/azure/app-service/overview-authentication-authorization)
- [Configure Microsoft Entra Authentication](https://learn.microsoft.com/en-us/azure/app-service/configure-authentication-provider-aad)
- [OpenID Connect Protocol](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc)

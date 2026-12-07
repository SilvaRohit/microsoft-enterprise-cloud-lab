# Lab 06 — Enterprise Application Single Sign-On (SSO)

**Status:** Completed  
**Platform:** Microsoft Entra ID  
**Authentication Protocol:** SAML 2.0  
**Application:** Microsoft Entra SAML Toolkit

## 1. Overview

This lab demonstrates enterprise application integration with Microsoft Entra ID using SAML 2.0 Single Sign-On.

The implementation enables centralized authentication, application assignment and federated identity management without maintaining separate application credentials for subsequent SSO access.

## 2. Objectives

- Configure an enterprise application in Microsoft Entra ID.
- Establish SAML federation between an Identity Provider and Service Provider.
- Configure SAML claims and signing certificates.
- Manage application access through user assignment.
- Validate successful federated authentication.

## 3. Architecture

```mermaid
sequenceDiagram
    participant U as Employee
    participant SP as SAML Application
    participant IDP as Microsoft Entra ID

    U->>SP: Access application
    SP->>U: Redirect with SAML authentication request
    U->>IDP: Submit authentication request
    IDP->>U: Authenticate user
    IDP->>U: Return signed SAML response
    U->>SP: Submit SAML response to ACS URL
    SP->>SP: Validate assertion and establish session
    SP->>U: Grant application access
```

Microsoft Entra ID acts as the Identity Provider (IdP), while the SAML Toolkit acts as the Service Provider (SP).

## 4. Implementation

### 4.1 Enterprise Application Registration

The Microsoft Entra SAML Toolkit was added from the enterprise application gallery.

![Enterprise Application](../screenshots/integration/lab06-01-enterprise-application.png)

### 4.2 SAML Configuration

SAML-based single sign-on was configured using the application-specific federation settings.

| Configuration | Purpose |
|---|---|
| Identifier (Entity ID) | Unique Service Provider identifier |
| Reply URL (ACS) | Endpoint receiving the SAML response |
| Sign-on URL | Application authentication entry point |
| Attributes and Claims | Identity information passed to the application |
| Signing Certificate | Verifies the authenticity of signed SAML responses or assertions |
| Login URL | Identity Provider authentication endpoint |
| Federation Metadata | Federation configuration and signing information |

![SAML Configuration](../screenshots/integration/lab06-02-saml-configuration.png)

### 4.3 User Assignment

The Finance test user was assigned directly to the enterprise application.

Direct user assignment enables application access management without requiring premium group-based application assignment.

![User Assignment](../screenshots/integration/lab06-03-user-assignment.png)

### 4.4 Service Provider Configuration

The SAML Toolkit was configured with Microsoft Entra federation information and the public signing certificate.

The generated application-specific federation endpoints were configured in Microsoft Entra ID to establish trust between both systems.

![SAML Application Configuration](../screenshots/integration/lab06-04-saml-app.png)

### 4.5 SSO Validation

The assigned test user successfully authenticated through Microsoft Entra ID and accessed the SAML application.

![Successful SSO](../screenshots/integration/lab06-05-successful-sso.png)

## 5. Authentication Protocol Comparison

| Protocol | Primary Purpose | Enterprise Use Case |
|---|---|---|
| SAML 2.0 | Federated authentication | Enterprise SaaS and ERP SSO |
| OAuth 2.0 | Authorization | API access and system integration |
| OpenID Connect | Authentication | Modern web and mobile applications |
| Kerberos | Network authentication | Active Directory domain environments |
| LDAP | Directory access | Legacy application integration |
| SCIM | Identity provisioning | Automated user provisioning and deprovisioning |

SAML uses XML-based assertions, while OpenID Connect uses JSON Web Tokens for identity information. OAuth 2.0 provides delegated or application authorization to protected resources.

## 6. Troubleshooting

| Issue | Resolution |
|---|---|
| Application not configured for SSO | Configure SAML as the single sign-on method and complete federation settings |
| Invalid Reply URL | Verify the application-specific ACS URL |
| Invalid audience | Verify the Entity ID matches the Service Provider |
| Certificate validation failure | Verify the signing certificate and expiration date |
| User access denied | Verify enterprise application assignment |
| Authentication failure | Review Microsoft Entra sign-in logs |

## 7. Security and Production Considerations

- Enforce application assignment where appropriate.
- Apply MFA and Conditional Access where supported and licensed.
- Monitor SAML signing certificate expiration and rotation.
- Validate assertion signatures, audience, issuer and expiration.
- Review application access periodically.
- Use SCIM provisioning where supported.
- Monitor authentication activity through Entra sign-in logs.

## 8. Lab Outcomes

- Enterprise application configuration.
- SAML 2.0 federated authentication.
- Identity Provider and Service Provider trust configuration.
- SAML signing certificate management fundamentals.
- Application access assignment.
- Successful Single Sign-On validation.

## 9. References

- [Microsoft Entra SAML Toolkit Integration](https://learn.microsoft.com/en-us/entra/identity/saas-apps/saml-toolkit-tutorial)
- [Microsoft Entra Single Sign-On](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/what-is-single-sign-on)
- [SAML Protocol](https://learn.microsoft.com/en-us/entra/identity-platform/single-sign-on-saml-protocol)

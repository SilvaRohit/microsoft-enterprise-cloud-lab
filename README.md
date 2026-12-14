# Microsoft Enterprise Cloud Lab

**Azure Cloud Engineering | Identity & Security | Enterprise Application Integration | IT Automation**

A hands-on enterprise cloud engineering portfolio demonstrating the design, implementation, security and automation of business applications using Microsoft Azure and Microsoft Entra ID.

This project uses Dolibarr ERP as a real-world business application to demonstrate secure cloud infrastructure, identity management, API integration, centralized secret management and automated business processes.

## Enterprise Solution Architecture

![Enterprise ERP Integration and Automation Architecture](screenshots/integration/lab09-30-enterprise-erp-integration-architecture.png)

The solution integrates Azure-hosted ERP infrastructure with centralized identity management, secure API gateways, application authentication, automated inventory monitoring and credential management.

## Technical Skills Demonstrated

| Domain | Technologies and Capabilities |
|---|---|
| Cloud Infrastructure | Azure App Service, Azure Database for MySQL, Virtual Networks, Azure Blob Storage |
| Identity & Access Management | Microsoft Entra ID, MFA, FIDO2, Passwordless Authentication, Enterprise Applications |
| Application Security | SAML 2.0, OAuth 2.0, OpenID Connect, JWT Validation, Application Roles |
| API Integration | Azure API Management, REST APIs, Microsoft Graph API, Postman |
| Cloud Security | Azure Key Vault, Managed Identities, Azure RBAC, Least-Privilege Access, Secret Rotation |
| Automation | Python, PowerShell, Azure CLI, Azure Logic Apps |
| Monitoring | Azure Monitor, API Performance Metrics, Authentication Logs, Workflow Run History |
| Business Applications | Dolibarr ERP, Procurement, Sales, Inventory and Financial Data |

## Implemented Labs

| Lab | Implementation | Status |
|---|---|---|
| 01 | [Microsoft Entra ID — Identity and Authentication](docs/01-identity-and-authentication.md) | Completed |
| 03 | [App Registrations and Service Principals](docs/03-app-registrations-and-service-principals.md) | Completed |
| 04 | [Microsoft Graph API and Employee Lifecycle Automation](docs/04-microsoft-graph-api.md) | Completed |
| 05 | [PowerShell Administration and Automation](docs/05-powershell-automation.md) | Completed |
| 06 | [Enterprise Application Single Sign-On](docs/06-enterprise-application-sso.md) | Completed |
| 07 | [Azure App Service Authentication](docs/07-azure-app-service-authentication.md) | Completed |
| 08 | [Secure ERP Integration with Azure API Management](docs/08-azure-api-management.md) | Completed |
| 09 | [Enterprise Business Process Automation with Azure Logic Apps](docs/09-azure-logic-apps.md) | Completed |
| 10 | [Managed Identities and Azure Key Vault](docs/10-managed-identities-and-key-vault.md) | Completed |

## Project Highlights

### Identity and Employee Lifecycle Automation

- Implemented Microsoft Entra ID user and security group administration.
- Configured passwordless authentication and FIDO2 passkeys.
- Implemented client secret and certificate-based application authentication.
- Automated employee onboarding, departmental transfers and offboarding using Microsoft Graph API, Python and PowerShell.
- Implemented bulk user provisioning, group assignment and directory reporting.

### Secure Enterprise ERP Integration

- Deployed a containerized Dolibarr ERP application on Azure App Service.
- Integrated Azure Database for MySQL Flexible Server using private network connectivity.
- Implemented SAML-based enterprise application SSO and OpenID Connect-based App Service authentication.
- Configured Azure API Management as a secure integration gateway.
- Implemented OAuth 2.0 client credentials, JWT validation, application roles, subscription keys and rate limiting.
- Configured ten read-only ERP API operations covering business application data.
- Validated API integrations using Postman, Python, PowerShell and cURL.

### Business Process Automation

Implemented an automated inventory monitoring and replenishment workflow using Azure Logic Apps.

The workflow:

1. Retrieves ERP product data through Azure API Management.
2. Parses and transforms business data.
3. Identifies products below their inventory alert thresholds.
4. Calculates recommended purchase quantities and estimated procurement costs.
5. Generates HTML inventory reports.
6. Stores reports securely in Azure Blob Storage.

### Centralized Secret Management

- Centralized application credentials using Azure Key Vault.
- Integrated API Management, Logic Apps and App Service with Key Vault using system-assigned Managed Identities.
- Implemented secret-level Azure RBAC.
- Migrated application scripts to runtime credential retrieval.
- Validated subscription key rotation without workflow configuration changes.
- Tested unauthorized secret access to demonstrate least-privilege authorization.

## Automation Scripts

Reusable automation scripts are available in the following directories:

| Directory | Purpose |
|---|---|
| [Python Scripts](scripts/python/) | Microsoft Graph API, certificate authentication, employee lifecycle automation and ERP integration |
| [PowerShell Scripts](scripts/powershell/) | Identity administration, bulk provisioning, group management, reporting and Key Vault integration |

The integration scripts retrieve application credentials at runtime rather than embedding secret values in source code.

## Security and Validation

The implementation demonstrates practical security controls and validation scenarios, including:

- Application and workload identity authentication.
- Least-privilege API permissions and Azure RBAC.
- Unauthorized application and secret access testing.
- API gateway authentication and authorization.
- Backend API access restrictions.
- Credential rotation and secret versioning.
- Private database connectivity.
- Secure automated report storage.

Each implemented lab includes technical documentation, configuration details, authentication flows, implementation screenshots and validation evidence.

## Repository Structure

```text
microsoft-enterprise-cloud-lab/
├── docs/
├── diagrams/
├── screenshots/
│   ├── identity/
│   ├── security/
│   ├── integration/
│   └── infrastructure/
├── scripts/
│   ├── python/
│   └── powershell/
├── configs/
├── tests/
└── README.md
```

## Project Status

**Core Implementation Completed**

The implemented labs cover enterprise identity management, cloud infrastructure, application integration, API security, business process automation and centralized credential management.

## About the Author

**Soe San Hein (Rohit)**

IT Infrastructure and Cloud Engineering professional with over eight years of experience across enterprise systems, cloud infrastructure, networking, business applications and IT operations.

This portfolio demonstrates the practical application of enterprise infrastructure experience to modern cloud engineering, identity security, automation and system integration.

[GitHub Profile](https://github.com/SilvaRohit)

## Disclaimer

This project is an independent technical portfolio implemented in a personal Azure lab environment for professional development and technical demonstration. It is not affiliated with Microsoft or Dolibarr.
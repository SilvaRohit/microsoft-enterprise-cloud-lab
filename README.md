# Lab 01 — Microsoft Entra ID: Identity and Authentication

## 1. Overview

This lab demonstrates the implementation of centralized identity management and modern authentication mechanisms using Microsoft Entra ID.

The implementation focuses on establishing a secure identity foundation, managing users and security groups, configuring multifactor authentication, implementing passwordless authentication, and enabling phishing-resistant authentication using FIDO2 passkeys.

The lab follows Microsoft's Zero Trust security principles and establishes the identity foundation for subsequent enterprise application integration and security implementations.

**Environment:** Personal Azure lab

**Licensing:** Microsoft Entra ID Free

**Status:** Implementation and validation

## 2. Objectives

- Establish centralized identity management using Microsoft Entra ID.
- Separate administrative and standard user identities.
- Configure security groups for controlled authentication policy deployment.
- Configure Microsoft Authenticator.
- Implement passwordless phone sign-in.
- Implement phishing-resistant FIDO2 passkey authentication.
- Explore biometric authentication using Apple Touch ID.
- Monitor and troubleshoot authentication activities.
- Validate authentication methods using Entra sign-in logs.
- Establish a foundation for enterprise Zero Trust security.

## 3. Architecture

### 3.1 Logical Architecture

```mermaid
flowchart TD
    A[Corporate Users and Devices]
    B[Microsoft Entra ID]
    C[Microsoft Authenticator]
    D[FIDO2 Passkey Provider]
    E[Users and Security Groups]
    F[Authentication Methods Policy]
    G[Microsoft My Apps]
    H[Azure Resources]
    I[Sign-in and Audit Logs]

    A -->|Authentication Request| B
    B <-->|Authentication Challenge| C
    B <-->|WebAuthn Challenge| D
    E --> B
    F --> B
    B -->|Authenticated Access| G
    B -->|Authentication and RBAC| H
    B -->|Authentication Events| I
```

### 3.2 Architecture Components

| Component | Responsibility |
|---|---|
| Microsoft Entra ID | Centralized identity and authentication |
| Users | Individual corporate identities |
| Security groups | Authentication policy targeting |
| Authentication methods policy | Controls permitted authentication methods |
| Microsoft Authenticator | MFA and passwordless phone sign-in |
| FIDO2 / WebAuthn | Phishing-resistant authentication |
| Apple Touch ID | Local biometric verification |
| Microsoft My Apps | Application access and authentication testing |
| Sign-in logs | Authentication monitoring and troubleshooting |
| Audit logs | Directory configuration and administrative activity monitoring |

### 3.3 Security Principles

The architecture follows the three fundamental principles of Zero Trust:

- Verify explicitly.
- Use least-privilege access.
- Assume breach.

The initial implementation targets dedicated pilot users rather than applying authentication changes across the entire tenant.

## 4. Environment and Prerequisites

### 4.1 Lab Environment

| Component | Configuration |
|---|---|
| Cloud platform | Microsoft Azure |
| Identity platform | Microsoft Entra ID |
| Identity licence | Entra ID Free |
| Client operating system | macOS |
| Client browser | Supported modern web browser |
| Mobile authentication | Microsoft Authenticator |
| Biometric authentication | Touch ID or mobile biometrics |
| Documentation | Markdown and architecture diagrams |
| Version control | GitHub |

### 4.2 Administrative Access

The existing Azure subscription is associated with a personal Microsoft account using a Gmail address.

Organizational cloud-native identities are used separately for enterprise authentication testing.

This separation avoids unnecessary changes to the original Azure subscription administrator while allowing controlled identity management experiments.

### 4.3 Required Access

- Existing Microsoft Entra tenant.
- Appropriate Entra administrative permissions.
- Access to Microsoft Entra Admin Center.
- Microsoft Authenticator installed on a supported mobile device.
- Dedicated organizational test user.
- Supported browser and passkey provider.

## 5. Implementation

### 5.1 User Management

Navigate to:

**Microsoft Entra Admin Center → Entra ID → Users → New user**

Create a cloud-native organizational test user.

Example configuration:

| Setting | Value |
|---|---|
| Display name | Finance Test User |
| User principal name | finance.test@tenant.onmicrosoft.com |
| User type | Member |
| Administrative roles | None |
| Account enabled | Yes |

The username shown above is a sanitized example.

Standard employee identities must not receive unnecessary administrative permissions.

### 5.2 Security Group Management

Navigate to:

**Entra ID → Groups → New group**

Create a dedicated security group.

| Setting | Value |
|---|---|
| Group name | SG-Passwordless-Pilot |
| Group type | Security |
| Membership type | Assigned |
| Members | Dedicated test users |

The security group provides a controlled scope for authentication method configuration.

Benefits include:

- Reduced deployment risk.
- Simplified policy targeting.
- Controlled authentication testing.
- Easier troubleshooting and rollback.
- Separation of pilot and production users.

### 5.3 Microsoft Authenticator Configuration

Navigate to:

**Entra ID → Authentication methods → Policies → Microsoft Authenticator**

Configure the authentication method.

| Setting | Configuration |
|---|---|
| Enable | Yes |
| Target | SG-Passwordless-Pilot |
| Authentication mode | Any |

The Any authentication mode allows both push-based MFA and passwordless phone sign-in.

Save the configuration.

### 5.4 Microsoft Authenticator Registration

Access the Microsoft Security Info portal:

https://mysignins.microsoft.com/security-info

Sign in using the organizational test account.

Registration procedure:

1. Select Add sign-in method.
2. Select Microsoft Authenticator.
3. Open Microsoft Authenticator on the mobile device.
4. Add a work or school account.
5. Scan the registration QR code.
6. Complete the verification process.
7. Confirm that Microsoft Authenticator appears in the registered authentication methods.

Registration makes the authentication method available to the user. It does not independently enforce MFA for every application or sign-in.

### 5.5 Passwordless Phone Sign-In

Passwordless phone sign-in allows users to authenticate without entering their account password.

Implementation procedure:

1. Open Microsoft Authenticator.
2. Select the registered organizational account.
3. Enable passwordless phone sign-in.
4. Complete device registration if required.
5. Open a private browser session.
6. Navigate to https://myapps.microsoft.com.
7. Enter the organizational username.
8. Select Authenticator passwordless sign-in.
9. Complete number matching.
10. Verify using the mobile device PIN or biometrics.

#### Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant E as Microsoft Entra ID
    participant M as Microsoft Authenticator

    U->>B: Initiate sign-in
    B->>E: Authentication request
    E->>B: Display verification number
    E->>M: Send authentication challenge
    U->>M: Complete number matching
    M->>U: Request biometric or PIN verification
    U->>M: Verify identity locally
    M->>E: Return authentication response
    E->>B: Return authentication result
    B->>U: Grant authenticated application access
```

#### Expected Outcome

- Authentication succeeds without entering the account password.
- The user verifies the request through Microsoft Authenticator.
- The authentication event is recorded in Entra sign-in logs.

#### Security Limitation

Authenticator passwordless phone sign-in improves authentication security but is not classified as phishing-resistant authentication.

FIDO2 passkeys provide stronger protection against credential phishing.

### 5.6 FIDO2 Passkey Authentication

FIDO2 authentication uses public-key cryptography and WebAuthn to provide phishing-resistant authentication.

Navigate to:

**Entra ID → Authentication methods → Policies → Passkey (FIDO2)**

Recommended pilot configuration:

| Setting | Configuration |
|---|---|
| Enable | Yes |
| Target | SG-Passwordless-Pilot |
| Self-service registration | Allowed |
| Passkey provider | Supported and explicitly permitted |
| Passkey type | Device-bound or synced, according to policy |
| Attestation | According to organizational requirements |

For initial compatibility testing, attestation enforcement may be disabled. Production requirements should be evaluated separately.

#### Passkey Registration

1. Sign in to the Microsoft Security Info portal.
2. Select Add sign-in method.
3. Select Passkey.
4. Choose an allowed passkey provider.
5. Complete local biometric or PIN verification.
6. Confirm successful passkey registration.
7. Verify that the registered passkey appears in Security Info.

Supported testing options include:

- Microsoft Authenticator passkeys.
- Supported Apple passkey providers.
- Physical FIDO2 security keys.

The selected provider must be compatible with the configured Entra authentication policy.

#### Passkey Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant E as Microsoft Entra ID
    participant A as Passkey Authenticator

    U->>B: Initiate sign-in
    B->>E: Authentication request
    E->>B: Generate WebAuthn challenge
    B->>A: Forward authentication challenge
    A->>U: Request biometric or PIN verification
    U->>A: Verify identity locally
    A->>A: Sign challenge using private key
    A->>B: Return signed authentication response
    B->>E: Submit authentication response
    E->>E: Verify signature and challenge
    E->>B: Return authentication result
    B->>U: Grant authenticated application access
```

#### Public-Key Cryptography

During passkey registration, the authenticator creates a cryptographic credential consisting of a public key and a private key.

- The public key is registered with Microsoft Entra ID.
- The private key remains protected by the authenticator or its secure credential provider.
- The authenticator signs authentication challenges.
- Microsoft Entra ID verifies the signed response using the registered public key.

The private key is not transmitted to Microsoft Entra ID.

#### Security Benefits

- Phishing-resistant authentication.
- Origin-bound authentication.
- Reduced dependency on passwords.
- Cryptographic challenge-response verification.
- Protection against credential replay.
- Reduced exposure to credential theft.

### 5.7 Biometric Authentication Using Apple Touch ID

Apple Touch ID can provide local user verification when authenticating with a compatible passkey provider.

The fingerprint itself is not the passkey.

Touch ID verifies the user locally and authorizes the authenticator to use the protected private key.

```mermaid
flowchart TD
    A[User]
    B[Apple Touch ID]
    C[Passkey Authenticator]
    D[Signed WebAuthn Challenge]
    E[Microsoft Entra ID]
    F[Authentication Successful]

    A --> B
    B -->|Local User Verification| C
    C --> D
    D --> E
    E -->|Signature Verified| F
```

Biometric information is not transmitted to Microsoft Entra ID.

If Apple Passwords is used as the passkey provider, the Entra authentication policy must permit the applicable synced passkey type and provider.

A policy restricted exclusively to Microsoft Authenticator device-bound passkeys may prevent Apple Passwords registration.

## 6. Authentication Method Comparison

| Authentication Method | Passwordless | Phishing-resistant |
|---|---|---|
| Password only | No | No |
| Password and SMS OTP | No | No |
| Password and Authenticator MFA | No | No |
| Authenticator passwordless phone sign-in | Yes | No |
| FIDO2 passkey | Yes | Yes |
| FIDO2 hardware security key | Yes | Yes |
| Windows Hello for Business | Yes | Yes |

The preferred enterprise authentication method depends on application compatibility, organizational security requirements, device management and licensing.

FIDO2 passkeys provide stronger phishing resistance than conventional push-based MFA.

## 7. Monitoring and Validation

### 7.1 Sign-in Logs

Navigate to:

**Entra ID → Monitoring & health → Sign-in logs**

Select the relevant interactive user sign-in event.

Review the following attributes:

| Attribute | Validation |
|---|---|
| User | Correct organizational test account |
| Application | Expected target application |
| Sign-in status | Success or failure |
| Authentication details | Actual authentication method used |
| IP address | Client connection information |
| Browser | Expected browser |
| Operating system | Expected client operating system |
| Authentication requirement | Applicable authentication requirement |
| Conditional Access | Not configured in this lab |

### 7.2 Passwordless Authentication Validation

Review the Authentication Details tab.

Expected authentication method:

- Passwordless phone sign-in.

Confirm that the authentication step succeeded and that no password was entered during the tested sign-in.

### 7.3 FIDO2 Authentication Validation

Review the Authentication Details tab.

Expected authentication method:

- Passkey (FIDO2), FIDO2 security key or the corresponding passkey authentication label.

The exact label may vary depending on the authentication provider and portal version.

A successful Authenticator passwordless phone sign-in must not be incorrectly recorded as a successful FIDO2 test.

### 7.4 Audit Logs

Navigate to:

**Entra ID → Monitoring & health → Audit logs**

Review relevant directory activities, including:

- User creation.
- Security group creation.
- Group membership changes.
- Authentication policy updates.
- Authentication method registration events, where available.

Audit logs support administrative accountability and configuration troubleshooting.

## 8. Test Cases and Results

### 8.1 Authentication Test Matrix

| Test ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-01 | Cloud-native user creation | User successfully created | To verify |
| TC-02 | Pilot security group creation | Group successfully created | To verify |
| TC-03 | Authentication policy targeting | Pilot user receives permitted methods | To verify |
| TC-04 | Authenticator registration | Authentication method registered | To verify |
| TC-05 | Authenticator MFA | Verification succeeds | To verify |
| TC-06 | Passwordless phone sign-in | Login without password | To verify |
| TC-07 | FIDO2 passkey registration | Passkey successfully registered | To verify |
| TC-08 | FIDO2 authentication | Passwordless passkey login succeeds | To verify |
| TC-09 | Touch ID authentication | Local biometric verification succeeds | To verify |
| TC-10 | Sign-in log validation | Correct authentication method recorded | To verify |
| TC-11 | Incorrect authentication attempt | Authentication rejected | Planned |
| TC-12 | Authentication policy exclusion | Restricted method unavailable to excluded user | Planned |

### 8.2 Acceptance Criteria

The lab is considered complete when:

- Organizational test identities are available.
- Authentication policies are correctly targeted.
- Microsoft Authenticator registration succeeds.
- Passwordless phone sign-in succeeds.
- FIDO2 passkey authentication succeeds.
- Authentication methods are verified through Entra sign-in logs.
- Administrative access remains unaffected.
- Implementation evidence is documented.

### 8.3 Implementation Evidence

Sanitized screenshots should be maintained in:

`../screenshots/identity/`

Recommended evidence:

| Filename | Description |
|---|---|
| 01-entra-test-user.png | Organizational test identity |
| 02-passwordless-pilot-group.png | Pilot security group |
| 03-authenticator-policy.png | Microsoft Authenticator policy |
| 04-passwordless-registration.png | Passwordless method registration |
| 05-passwordless-signin-log.png | Successful passwordless authentication |
| 06-fido2-policy.png | FIDO2 authentication policy |
| 07-passkey-registration.png | Registered passkey |
| 08-fido2-signin-log.png | Successful FIDO2 authentication |
| 09-audit-logs.png | Relevant directory audit events |

Evidence files should only be referenced as completed after they have been captured and sanitized.

## 9. Troubleshooting

### 9.1 Personal Microsoft Account Authentication Error

Observed error:

> Selected user account does not exist in tenant 'Microsoft Services' and cannot access the application in that tenant.

#### Cause

The selected personal Microsoft account was used to access an organizational authentication management application that expected a compatible organizational identity.

#### Resolution

Use the appropriate identity management portal.

Personal Microsoft account:

https://account.microsoft.com/security

Organizational Microsoft Entra account:

https://mysignins.microsoft.com/security-info

Use cloud-native organizational test accounts for enterprise authentication testing.

### 9.2 Passwordless Authentication Option Unavailable

Potential causes:

- Microsoft Authenticator policy disabled.
- User not included in the targeted security group.
- Incorrect authentication mode.
- Incomplete Authenticator registration.
- Passwordless phone sign-in not configured.
- Device registration requirements not satisfied.

Resolution:

1. Verify the authentication methods policy.
2. Verify pilot group membership.
3. Review registered authentication methods.
4. Complete passwordless phone sign-in registration.
5. Retest using a private browser session.

### 9.3 FIDO2 Passkey Registration Failure

Potential causes:

- FIDO2 authentication method disabled.
- User excluded from the policy.
- Unsupported passkey provider.
- Device-bound or synced passkey restrictions.
- Authenticator identifier restrictions.
- Unsupported operating system or browser.
- Attestation requirements not satisfied.

Resolution:

1. Review the FIDO2 authentication policy.
2. Verify user and group targeting.
3. Confirm provider compatibility.
4. Review passkey type restrictions.
5. Review attestation and authenticator restrictions.
6. Retry registration.

### 9.4 Authentication Method Does Not Match Expected Result

If the sign-in log shows Authenticator passwordless phone sign-in instead of FIDO2, the user authenticated using a different method.

Resolution:

- Start a new private browser session.
- Explicitly select the passkey authentication option.
- Complete authentication using the registered passkey.
- Review the corresponding sign-in event.

### 9.5 Premium Licence Trial Activation

During the lab, Microsoft Entra premium trial activation was explored to enable Conditional Access.

The trial checkout presented additional billing and tax registration requirements.

Conditional Access implementation was therefore deferred to avoid unnecessary subscription costs and billing complications.

The initial authentication lab continues using available Entra ID Free capabilities.

Detailed Conditional Access implementation will be maintained separately in:

[Lab 02 — Conditional Access](02-conditional-access.md)

## 10. Security Considerations and Rollback

### 10.1 Security Considerations

- Separate administrative and standard employee identities.
- Apply least-privilege access.
- Use dedicated pilot security groups.
- Maintain independent administrator access.
- Avoid unnecessary tenant-wide policy changes.
- Protect administrative identities with MFA.
- Review authentication logs regularly.
- Prefer phishing-resistant authentication where supported.
- Maintain alternative authentication and recovery methods.
- Never publish authentication secrets or registration QR codes.

### 10.2 Rollback Procedure

If an authentication method causes unexpected access issues:

1. Maintain an active independent administrator session.
2. Verify alternative authentication methods.
3. Remove affected test users from the pilot group where appropriate.
4. Restore the previous authentication policy configuration.
5. Remove affected passkeys if necessary.
6. Re-register authentication methods where required.
7. Verify successful user authentication.
8. Confirm administrative access remains available.
9. Document the incident and corrective action.

Do not remove a user's only working authentication method without establishing a recovery mechanism.

## 11. Licensing and Cost Management

The initial lab uses Microsoft Entra ID Free and an existing Azure subscription.

Premium capabilities are not required for the basic authentication experiments covered in this document.

| Capability | Licensing Consideration |
|---|---|
| User and group management | Entra ID Free |
| Microsoft Authenticator registration | Entra ID Free |
| Passwordless phone sign-in | Entra ID Free |
| FIDO2 passkey authentication | Entra ID Free |
| Basic sign-in monitoring | Entra ID Free, subject to retention limits |
| Conditional Access | Entra ID P1 or equivalent |
| Risk-based Conditional Access | Entra ID P2 or equivalent |
| Privileged Identity Management | Appropriate premium licence |

Conditional Access and other premium identity security features are outside the implementation scope of this lab.

## 12. Lessons Learned

- Personal Microsoft accounts and organizational Entra identities require different authentication management approaches.
- Authentication method registration and authentication enforcement are separate concepts.
- Security groups enable controlled authentication policy deployment.
- Passwordless authentication does not automatically mean phishing-resistant authentication.
- FIDO2 uses public-key cryptography rather than reusable passwords.
- Biometric verification occurs locally and is not transmitted to Entra ID.
- Authentication logs are essential for validating the actual authentication method.
- Licensing requirements must be assessed before implementing premium security capabilities.
- Enterprise authentication changes should include pilot testing and rollback planning.

## 13. Next Steps

The identity foundation established in this lab will support subsequent implementations:

- Application registrations.
- Enterprise applications.
- Service principals.
- Microsoft Graph API.
- PowerShell identity automation.
- OAuth 2.0 and OpenID Connect.
- Enterprise application single sign-on.
- Azure App Service authentication.
- Conditional Access when appropriate licensing becomes available.

## 14. References

- [Microsoft Entra documentation](https://learn.microsoft.com/en-us/entra/)
- [Microsoft Entra authentication methods](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-methods)
- [Passwordless phone sign-in](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone)
- [Passkey authentication](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-enable-passkey-fido2)
- [Microsoft Entra sign-in logs](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins)
- [Microsoft Zero Trust](https://learn.microsoft.com/en-us/security/zero-trust/)
- [Microsoft Entra pricing](https://www.microsoft.com/en-us/security/business/microsoft-entra-pricing)

---

*This document is part of the Microsoft Enterprise Cloud Lab portfolio and represents an independent technical implementation in a personal Azure environment.*
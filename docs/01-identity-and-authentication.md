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
- Cryptographic challenge-response verification
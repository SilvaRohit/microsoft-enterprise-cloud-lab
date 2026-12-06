# Lab 01 — Microsoft Entra ID: Identity and Authentication

## 1. Overview

This lab demonstrates workforce identity management, passwordless authentication and phishing-resistant authentication using Microsoft Entra ID.

The implementation includes user administration, security group targeting, Microsoft Authenticator, FIDO2 passkeys and authentication monitoring.

**Environment:** Microsoft Entra ID Free  
**Status:** Implemented

## 2. Architecture

```mermaid
flowchart TD
    A[Finance User] --> C[Microsoft Entra ID]
    B[Procurement User] --> C
    C --> D[Authentication Methods Policy]
    D --> E[Microsoft Authenticator MFA]
    D --> F[Passwordless Phone Sign-in]
    D --> G[FIDO2 Passkeys]
    G --> H[Device-bound Authenticator Passkey]
    G --> I[Synced iCloud Keychain Passkey]
    C --> J[Microsoft Cloud Applications]
    C --> K[Interactive Sign-in Logs]
```

## 3. Lab Environment

| Component | Configuration |
|---|---|
| Identity Provider | Microsoft Entra ID |
| Licence | Entra ID Free |
| Test Users | Finance and Procurement |
| Security Group | SG-Passwordless-Pilot |
| Client Platform | macOS and iOS |
| Authenticator | Microsoft Authenticator |
| Passkey Providers | Microsoft Authenticator and iCloud Keychain |
| Biometric Verification | Touch ID |

## 4. Implementation

### 4.1 Workforce User Administration

Created two cloud-only workforce accounts representing Finance and Procurement departments.

Navigation:

Entra ID → Users → New user

The accounts are intended for standard workforce authentication testing, separate from administrative identities.

![Entra ID Users](../screenshots/identity/01-entra-users.png)

### 4.2 Security Group Configuration

Created an assigned security group named `SG-Passwordless-Pilot` for authentication policy targeting.

Navigation:

Entra ID → Groups → New group

![Pilot Security Group](../screenshots/identity/02-pilot-security-group.png)

Group-based targeting enables controlled authentication deployments before organization-wide rollout.

### 4.3 Microsoft Authenticator Configuration

Navigation:

Entra ID → Authentication methods → Microsoft Authenticator

| Setting | Configuration |
|---|---|
| Enable | On |
| Target | SG-Passwordless-Pilot |
| Authentication Mode | Any |

The Any authentication mode supports both push-based MFA and passwordless phone sign-in.

![Microsoft Authenticator Policy](../screenshots/identity/03-authenticator-policy.png)

### 4.4 Passwordless Phone Sign-in

Registered Microsoft Authenticator through Microsoft Security info and enabled passwordless phone sign-in.

Registration portal:

https://mysignins.microsoft.com/security-info

Authentication flow:

1. Enter the organizational username.
2. Select Authenticator sign-in.
3. Complete number matching.
4. Verify identity using the mobile device PIN or biometrics.
5. Complete authentication without entering the account password.

![Finance User Authentication Methods](../screenshots/identity/05.1-registered-authentication-methods.png)

Passwordless phone sign-in satisfies MFA requirements but is not classified as phishing-resistant authentication.

### 4.5 FIDO2 Passkey Configuration

Navigation:

Entra ID → Authentication methods → Passkey (FIDO2)

| Profile | Target | Passkey Type |
|---|---|---|
| Default passkey profile | All users | Device-bound and synced |
| Authenticator-Passkey-Pilot | SG-Passwordless-Pilot | Device-bound |

![FIDO2 Profile Configuration](../screenshots/identity/04.1-fido2-policy.png)

![FIDO2 Policy Assignments](../screenshots/identity/04.2-fido2-policy.png)

The default profile permits synced passkeys. The pilot profile provides additional device-bound authenticator configuration.

Overlapping profiles must be reviewed before implementing a strictly restricted production pilot.

### 4.6 Passkey Registration

Registered the following authentication methods for the Procurement user:

- Microsoft Authenticator passwordless phone sign-in.
- Device-bound Microsoft Authenticator passkey on iOS.
- Synced iCloud Keychain passkey on macOS.

![Procurement User Authentication Methods](../screenshots/identity/05.2-registered-authentication-methods.png)

FIDO2 uses asymmetric cryptography. The authenticator protects the private key, while Microsoft Entra ID registers the public key.

Touch ID performs local user verification. Fingerprint information is not transmitted to Microsoft Entra ID.

### 4.7 FIDO2 Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant E as Entra ID
    participant P as Passkey Authenticator

    U->>B: Select Passkey Sign-in
    B->>E: Request Authentication
    E-->>B: WebAuthn Challenge
    B->>P: Request Signed Assertion
    U->>P: Biometric or PIN Verification
    P-->>B: Signed Assertion
    B->>E: Submit Assertion
    E->>E: Verify Origin and Signature
    E-->>B: Authentication Successful
```

## 5. Authentication Method Comparison

| Authentication Method | Passwordless | MFA | Phishing-Resistant |
|---|---|---|---|
| Password only | No | No | No |
| Password + SMS OTP | No | Yes | No |
| Email OTP (B2B) | Yes | No, by itself | No |
| Password + TOTP | No | Yes | No |
| Password + Authenticator push | No | Yes | No |
| Authenticator phone sign-in | Yes | Yes | No |
| Device-bound FIDO2 passkey | Yes | Yes | Yes |
| Synced FIDO2 passkey | Yes | Yes | Yes |
| FIDO2 hardware security key | Yes | Yes | Yes |
| Windows Hello for Business | Yes | Yes | Yes |
| Certificate-based authentication | Yes | Configuration-dependent | Configuration-dependent |

### 5.1 Symmetric vs Asymmetric Authentication

| Feature | Symmetric | Asymmetric |
|---|---|---|
| Credential | Shared secret | Public/private key pair |
| Example | TOTP | FIDO2 |
| Authentication Proof | Generated OTP | Signed challenge |
| Security Consideration | Shared secret protection | Private key protection |

FIDO2 achieves phishing resistance through public-key cryptography and WebAuthn origin binding.

### 5.2 Device-Bound vs Synced Passkeys

| Feature | Device-Bound | Synced |
|---|---|---|
| Credential Storage | Specific authenticator | Supported synchronization provider |
| Cross-Device Availability | Uses original authenticator | Available across approved devices |
| Recovery | Alternate credential or re-enrollment | Provider-dependent recovery |
| Phishing Resistance | Yes | Yes |
| Lab Provider | Microsoft Authenticator | iCloud Keychain |

### 5.3 Authentication Threats

| Threat | OTP / Push MFA | FIDO2 Passkey |
|---|---|---|
| Credential Phishing | Susceptible to relay | Resistant |
| SIM Swapping | Relevant to SMS | Not directly applicable |
| MFA Fatigue | Relevant to push | No conventional push approval |
| Session Token Theft | Risk remains | Risk remains |
| Endpoint Compromise | Risk remains | Risk remains |

## 6. Monitoring and Validation

Navigation:

Entra ID → Monitoring & health → Sign-in logs → Interactive sign-ins

Reviewed authentication activity, sign-in status and available authentication details.

![Interactive Sign-in Logs](../screenshots/identity/06-signin-logs.png)

| Test | Status |
|---|---|
| Workforce user creation | Completed |
| Security group configuration | Completed |
| Microsoft Authenticator policy | Completed |
| Passwordless phone sign-in enrollment | Completed |
| Device-bound passkey enrollment | Completed |
| Synced passkey enrollment | Completed |
| Interactive sign-in monitoring | Completed |
| Method-specific sign-in evidence | Additional capture pending |

Credential registration and successful sign-in are separate validation activities. Individual Authentication Details provide stronger evidence of the authentication method used.

## 7. Troubleshooting

| Issue | Recommended Action |
|---|---|
| Authenticator unavailable | Verify policy targeting and registration |
| Passwordless sign-in unavailable | Verify authentication mode and device registration |
| FIDO2 registration unavailable | Review profile settings and recent MFA |
| Synced passkey unavailable | Verify iCloud Keychain and applicable policy |
| Interrupted sign-in | Review sign-in error and authentication details |

## 8. Security and Licensing Considerations

- Separate administrative and workforce identities.
- Use security groups for controlled authentication deployment.
- Prefer phishing-resistant authentication for sensitive access.
- Maintain alternate authentication and recovery methods.
- Review overlapping authentication policy assignments.
- Monitor authentication activity and remove unused credentials.
- Never publish passwords, authentication QR codes or recovery credentials.

Authentication methods policies determine which methods users can register and use. Conditional Access determines access enforcement requirements.

| Capability | Licence |
|---|---|
| User and group administration | Entra ID Free |
| Microsoft Authenticator | Entra ID Free |
| FIDO2 passkeys | Entra ID Free |
| Conditional Access | Entra ID P1 |
| Risk-based Conditional Access | Entra ID P2 |
| Intune device management | Appropriate Intune licence |

Conditional Access is deferred until the required licensing is available.

## 9. Enterprise Use Cases

- Centralized workforce identity management.
- Passwordless authentication deployment.
- Phishing-resistant authentication for privileged accounts.
- Department-based authentication pilot programs.
- Authentication monitoring and troubleshooting.
- Future integration with Intune and Conditional Access.

## 10. References

- [Microsoft Entra authentication methods](https://learn.microsoft.com/en-us/entra/identity/authentication/overview-authentication)
- [Passwordless phone sign-in](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone)
- [FIDO2 passkey configuration](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2)
- [Authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths)
- [Microsoft Entra sign-in logs](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins)
- [WebAuthn specification](https://www.w3.org/TR/webauthn-3/)

---

**Lab Status:** Configuration and credential enrollment completed.

**Next Lab:** [App Registrations and Service Principals](03-app-registrations-and-service-principals.md)

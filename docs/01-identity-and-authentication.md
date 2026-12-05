# Lab 01 — Microsoft Entra ID: Identity and Authentication

## 1. Overview

This lab uses a personal Microsoft Entra ID Free tenant to model two workforce identities, Finance User and Procurement User. It covers user and group setup, Microsoft Authenticator, passwordless phone sign-in, and FIDO2 passkeys. Interactive sign-in logs provide the evidence for testing each method.

**Lab status** — Configuration and enrollment documented. Method-specific sign-in evidence pending.

## 2. Objectives

- Create dedicated workforce test identities and use separate accounts for administration.
- Use an assigned security group to control access to Microsoft Authenticator and apply a FIDO2 pilot profile.
- Enroll passwordless phone sign-in, a device-bound Microsoft Authenticator passkey, and a synced iCloud Keychain passkey.
- Compare password-based MFA, passwordless authentication, and phishing-resistant authentication.
- Validate each sign-in method using the authentication steps and outcome recorded by Entra.
- Explore how local verification, such as Touch ID, works in a supported passkey flow.

## 3. Architecture

### 3.1 Logical architecture

```mermaid
flowchart TD
    U["Finance and Procurement test users"] --> B["Browser on macOS"]
    B <-->|"Interactive sign-in"| E["Microsoft Entra ID"]
    E <-->|"Push or phone sign-in challenge"| M["Microsoft Authenticator on iPhone"]
    B <-->|"WebAuthn challenge and signed response"| F["Passkey authenticator"]
    G["Entra users and security groups"] --> P["Authentication methods policy"]
    P -->|"Method eligibility and profile settings"| E
    E -->|"Application sign-in"| A["My Apps and My Sign-ins"]
    E -->|"Interactive sign-in events"| L["Entra sign-in logs"]
```

The **Authentication methods policy** controls which methods an eligible user can register and use. **Security info** lists the credentials enrolled by that user. The sign-in event’s **Authentication Details** shows which methods were used in the flow and their results. Entra audit logs cover administrative changes to the directory and its settings. [Authentication strengths and method eligibility](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strength-how-it-works) · [Sign-in event details](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-in-log-activity-details#authentication-details)

### 3.2 Scope and enforcement

Microsoft Authenticator is scoped to `SG-Passwordless-Pilot`. Passkey (FIDO2) has two Include assignments, one for **All users** and one for the pilot group. The two scopes are shown in §5.6.

This lab applies least privilege by using standard accounts for testing and separate administrative access for policy changes. The Authentication methods policy makes credentials available. Conditional Access authentication strengths can require an approved method when a user accesses a resource. Entra ID Free supports passkey enrollment and sign-in. Conditional Access authentication strengths require Entra ID P1 or higher. [Passkey availability](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2) · [Entra licensing](https://learn.microsoft.com/en-us/entra/fundamentals/licensing)

## 4. Environment and prerequisites

| Component | Lab configuration |
| --- | --- |
| Environment | Personal Azure lab with a Microsoft Entra workforce tenant |
| Identity license | Microsoft Entra ID Free |
| Test users | Finance User and Procurement User |
| Browser and desktop | Chrome on macOS, with a new Incognito session for each test |
| Mobile authenticator | Microsoft Authenticator on iPhone |
| Passkey providers | Microsoft Authenticator on iOS and iCloud Keychain on macOS |
| Test portals | Microsoft My Apps and My Sign-ins |
| Evidence | Entra admin center, user Security info, and interactive sign-in logs |

Use an account authorized to create users and groups for directory setup. Use an **Authentication Policy Administrator** for authentication method policies and a **Reports Reader** or another authorized role to inspect sign-in logs. The existing Azure subscription uses a personal Microsoft account. The two Entra workforce accounts are the identities used for this lab’s sign-in tests. [Authentication policy permissions](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone#enable-passwordless-phone-sign-in-authentication-methods) · [Sign-in logs access](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-ins)

Before enrolling a passkey, confirm that the user has a supported browser, device, and passkey provider. Start enrollment after completing MFA. Microsoft requires a recent MFA verification within five minutes for FIDO2 registration. [FIDO2 prerequisites](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2#prerequisites)

## 5. Implementation

### 5.1 Create the test users

In the **Microsoft Entra admin center**, go to **Entra ID → Users → New user**. Create the following cloud-only **Member** accounts. Use the tenant’s own domain when creating them. The user principal names below are examples.

| Display name | Example user principal name | User type | Intended access |
| --- | --- | --- | --- |
| Finance User | `finance@tenant.onmicrosoft.com` | Member | Standard test user |
| Procurement User | `procurement@tenant.onmicrosoft.com` | Member | Standard test user |

Verify that both accounts appear in **All users** with on-premises synchronization shown as **No**. Keep directory and Azure administrative roles separate from the test identities.

### 5.2 Configure the pilot security group

In **Entra ID → Groups**, create `SG-Passwordless-Pilot` as a **Security** group with **Assigned** membership. Add Finance User and Procurement User as the intended pilot members. Confirm both display names in the group’s **Members** view. The committed group overview shows two direct users.

### 5.3 Configure Microsoft Authenticator

Under **Entra ID → Authentication methods → Policies → Microsoft Authenticator**, apply the following settings and save.

| Setting | Value shown in the lab |
| --- | --- |
| Enable | On |
| Include target | Select groups |
| Group | `SG-Passwordless-Pilot` |
| Authentication mode | Any |
| Registration | Optional |

**Any** makes both push-based MFA and passwordless phone sign-in available to the scoped users. The sign-in flow and applicable policy determine when MFA is required. [Microsoft Authenticator modes](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone#enable-passwordless-phone-sign-in-authentication-methods)

### 5.4 Register Microsoft Authenticator

1. Sign in to [Security info](https://mysignins.microsoft.com/security-info) as the test user.
2. Select **Add sign-in method** and choose the Authenticator app.
3. In Microsoft Authenticator on the iPhone, add a **Work or school account**. Follow the on-screen steps to scan the registration QR code and complete verification.
4. Check that **Microsoft Authenticator** appears in **Security info**. Repeat for the second account.

### 5.5 Enable passwordless phone sign-in

1. In Authenticator, select the registered work account and choose **Set up Passwordless sign-in requests**. Complete the setup prompts, including tenant device registration if prompted.
2. Open a new Incognito window and go to [My Apps](https://myapps.microsoft.com/). Enter the organizational username. If needed, open **Other ways to sign in** and choose **Approve a request on my Authenticator app**.
3. Match the number displayed in the browser, then verify on the phone using the device PIN or biometric.
4. Confirm application access and open the corresponding interactive sign-in event in Entra.

Finance User and Procurement User both show a **Microsoft Authenticator** entry labeled **Passwordless sign-in** on iPhone. §7 lists the evidence needed to verify a fresh phone sign-in. [Microsoft’s phone sign-in flow](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone#sign-in-with-a-passwordless-credential)

```mermaid
sequenceDiagram
    actor U as User
    participant B as Browser
    participant E as Microsoft Entra ID
    participant M as Microsoft Authenticator
    U->>B: Start phone sign-in
    B->>E: Request sign-in
    E-->>B: Display a number
    E->>M: Send sign-in request
    U->>M: Match number and verify with PIN or biometrics
    M-->>E: Return approval
    E-->>B: Complete sign-in
```

### 5.6 Configure and register a FIDO2 passkey

Open **Entra ID → Authentication methods → Policies → Passkey (FIDO2)**. The **Configure** tab holds the passkey profiles and the **Allow self-service set-up** setting, which is selected in the lab. The **Enable and target** tab has the method enabled and shows the two Include assignments below.

| Profile | Include target | Passkey types | Enforce attestation | Key restrictions |
| --- | --- | --- | --- | --- |
| Default passkey profile | All users | Device-bound and synced | No | No |
| `Authenticator-Passkey-Pilot` | `SG-Passwordless-Pilot` | Device-bound | No | Yes |

Entra evaluates applicable profiles independently. If a pilot user is covered by both assignments, a passkey can qualify under either profile. Of the two configured profiles, the **Default passkey profile** allows the synced credential type used by iCloud Keychain. [How Entra evaluates profile assignments](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2#apply-a-passkey-profile-to-a-targeted-group)

The pilot screenshot shows that key restrictions are enabled. Use the profile’s detail view to verify its actual allow or block list of Authenticator Attestation Globally Unique Identifiers (AAGUIDs). With attestation off, those identifiers have limited value for verifying device provenance. [Passkey profile settings](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2#passkey-profiles)

#### Register the device-bound Authenticator passkey

1. Open [Security info](https://mysignins.microsoft.com/security-info) as Procurement User and complete MFA.
2. Select **Add sign-in method → Passkey in Microsoft Authenticator**.
3. Open the Procurement account in Authenticator and choose **Create a passkey**. If prompted, enable Authenticator as a passkey provider in iOS. Complete MFA and the local verification prompts.
4. Return to the browser to finish setup. In **Security info**, verify that **Passkey (Device bound)** is listed with provider **Microsoft Authenticator** and the label **Authenticator - iOS**.
5. For a fresh sign-in, choose **Face, fingerprint, PIN or security key** under **Other ways to sign in**. When testing from the Mac with the iPhone passkey, follow the browser’s cross-device prompt and scan the QR code with the iPhone Camera. Select the Authenticator passkey and verify on the iPhone. Record the result in the matching Entra sign-in event.

[Register an Authenticator passkey](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-register-passkey-authenticator) · [Sign in with an Authenticator passkey](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-sign-in-passkey-authenticator)

#### Register the synced iCloud Keychain passkey on macOS

1. With iCloud Keychain enabled on the Mac, open [Security info](https://mysignins.microsoft.com/security-info) as Procurement User and complete MFA.
2. Select **Add sign-in method → Passkey**. In the browser or macOS prompt, save the credential to **Apple Passwords (iCloud Keychain)** and complete local verification.
3. In **Security info**, confirm that **Passkey (Synced)** appears with **iCloud Keychain**.
4. For a fresh sign-in on the Mac, select the Procurement passkey from iCloud Keychain and complete the Mac’s verification prompt. Record the selected credential and the matching Entra sign-in event for §7.

[Register a synced Entra passkey](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-register-passkey) · [Sign in with a synced Entra passkey](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-sign-in-passkey) · [Use a passkey on Mac](https://support.apple.com/en-au/guide/passwords/mchl4af65d1a/2.0/mac/26)

#### Passkey sign-in and local verification

```mermaid
sequenceDiagram
    actor U as User
    participant B as Browser
    participant E as Microsoft Entra ID
    participant P as Passkey authenticator
    U->>B: Choose passkey sign-in
    B->>E: Request sign-in
    E-->>B: Return a WebAuthn challenge
    B->>P: Request a signed assertion
    P->>U: Request local verification
    U->>P: Verify with PIN or biometrics
    P-->>B: Return signed assertion
    B->>E: Submit assertion
    E->>E: Verify challenge, origin, and signature
    E-->>B: Complete sign-in
```

Touch ID can verify the user locally when the synced iCloud Keychain passkey is selected on a supported Mac. For the device-bound Authenticator passkey, the iPhone verifies the user even when sign-in starts on the Mac. In both cases, Entra verifies the signed assertion using the credential’s registered public key. [Use a passkey on Mac](https://support.apple.com/en-au/guide/passwords/mchl4af65d1a/2.0/mac/26) · [Cross-device sign-in on iOS](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-sign-in-passkey-authenticator#cross-device-authentication-ios) · [Entra passkey flow](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-passkeys-fido2)

## 6. Authentication Method Comparison

**MFA** uses different factor types, such as knowledge of a password and possession of a registered phone. **Passwordless** describes sign-in without entering the Entra account password. **Phishing-resistant MFA** binds the authentication proof to the legitimate service, protecting it against relay through a look-alike sign-in page.

| Method | Authentication flow | Passwordless | Satisfies MFA | Phishing-resistant MFA | Enterprise fit and trade-off |
| --- | --- | --- | --- | --- | --- |
| Password only | The user enters the account password. | No | No | No | Legacy compatibility. Exposed to credential reuse and phishing. |
| Password + SMS code | The user enters a password and a code sent to the registered number. | No | Yes | No | Transitional fallback where permitted. Exposed to code phishing and SIM swapping. |
| Email one-time passcode | The user enters a code sent to the guest’s mailbox. | Yes, for this Entra flow | No, by itself | No | Entra B2B guest fallback. Assurance depends on control of the mailbox. |
| Password + time-based one-time password (TOTP) | The user enters a password and a code generated by an authenticator app or time-based token. | No | Yes | No | Transitional MFA with offline code generation. A valid code can still be phished. |
| Password + Authenticator push | The user enters a password and approves a number-matched prompt. | No | Yes | No | Workforce MFA during migration. Number matching reduces accidental approval and push fatigue. |
| Authenticator passwordless phone sign-in | The user matches the number on a registered phone and verifies with a PIN or biometric. | Yes | Yes | No | Removes account password entry. The request can still be socially engineered. |
| Device-bound FIDO2 passkey in Authenticator | The phone unlocks the credential after local verification and signs a WebAuthn challenge. | Yes | Yes | Yes | Phishing-resistant workforce sign-in. Plan for device replacement and re-enrollment. |
| Synced FIDO2 passkey | A provider such as iCloud Keychain makes the credential available across the user’s approved devices. | Yes | Yes | Yes | Convenient across devices. Assurance depends on the provider’s sync and recovery controls. |
| FIDO2 hardware security key | The user presents the physical key and verifies locally, typically with a key PIN. | Yes | Yes | Yes | Suited to privileged accounts and controlled rollouts. Plan for issuance and spares. |
| Windows Hello for Business | A PIN or biometric unlocks the Windows device-bound key. | Yes | Yes | Yes | Suited to managed Windows endpoints. Requires device provisioning. |
| Entra certificate-based authentication (CBA) | The user proves possession of the private key for an X.509 certificate, such as with a PIN-protected smart card. | Yes | With multifactor binding | With multifactor binding | Suited to organizations with a public key infrastructure, certificate issuance, and revocation processes. |

[Entra authentication methods](https://learn.microsoft.com/en-us/entra/identity/authentication/overview-authentication) · [Built-in authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths) · [B2B email passcodes](https://learn.microsoft.com/entra/external-id/one-time-passcode) · [MFA threat comparison](https://www.cisa.gov/sites/default/files/2023-01/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf#page=2) · [Certificate binding rules](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-certificate-based-authentication-technical-deep-dive#authentication-binding-policy)

### 6.1 Cryptography and credential storage

- **TOTP uses symmetric cryptography.** The authenticator and verifier use the same secret and time step to compute a short-lived code with a keyed hash. SMS and email codes are delivered through their respective channels. [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238)
- **WebAuthn uses asymmetric cryptography.** The authenticator signs with its private key. Entra uses the registered public key to verify the assertion, including the fresh challenge and the expected origin. [WebAuthn specification](https://www.w3.org/TR/webauthn-3/) · [Entra passkey overview](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-passkeys-fido2)
- **Passkey storage changes recovery and device assurance.** A device-bound key stays with its authenticator. A synced passkey uses encrypted copies managed by an approved provider, such as Apple Passwords. Both types retain WebAuthn’s phishing resistance. When Entra requires attestation, it verifies supported device-bound authenticators and excludes synced passkeys. [Passkey storage and attestation](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-passkeys-fido2) · [Apple Passwords as an Entra passkey provider](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2#enable-synced-passkeys)

## 7. Validation and evidence

### 7.1 Committed screenshots

| Evidence | What it establishes |
| --- | --- |
| [`01-entra-users.png`](../screenshots/identity/01-entra-users.png) | Finance User and Procurement User appear as Member accounts with on-premises sync shown as No. |
| [`02-pilot-security-group.png`](../screenshots/identity/02-pilot-security-group.png) | `SG-Passwordless-Pilot` is a cloud security group with assigned membership and two direct users. |
| [`03-authenticator-policy.png`](../screenshots/identity/03-authenticator-policy.png) | Microsoft Authenticator is enabled for the pilot group with authentication mode Any. |
| [`04.1-fido2-policy.png`](../screenshots/identity/04.1-fido2-policy.png) | Self-service setup is allowed. The two profile rows show passkey types, attestation settings, and key restriction status. |
| [`04.2-fido2-policy.png`](../screenshots/identity/04.2-fido2-policy.png) | The default profile is included for All users and the named pilot profile is included for the pilot group. |
| [`05.1-registered-authentication-methods.png`](../screenshots/identity/05.1-registered-authentication-methods.png) | Finance User has registered Authenticator passwordless sign-in on iPhone. |
| [`05.2-registered-authentication-methods.png`](../screenshots/identity/05.2-registered-authentication-methods.png) | Procurement User has Authenticator passwordless phone sign-in, **Passkey (Synced)** in iCloud Keychain, and **Passkey (Device bound)** in Microsoft Authenticator on iOS. |
| [`06-signin-logs.png`](../screenshots/identity/06-signin-logs.png) | The interactive event list shows successful sign-ins for both users and one interrupted Finance event. Open an individual event to determine the method and outcome of each authentication step. |

Crop or redact real account addresses, tenant details, object IDs, and sign-in request IDs from public captures. Preserve the test-user aliases, policy selections, authentication method labels, and results.

### 7.2 Test plan

| Test | Expected evidence | Status |
| --- | --- | --- |
| Verify pilot membership | The group’s **Members** view lists Finance User and Procurement User. | Member capture pending |
| Finance User — password plus Authenticator push | A fresh sign-in that prompts for MFA shows successful password and Authenticator push steps. | Method confirmation pending |
| Finance User — passwordless phone sign-in | The browser completes sign-in using the number-matched phone request. Authentication Details identifies Authenticator phone sign-in. | Enrolled. Method confirmation pending. |
| Procurement User — device-bound Authenticator passkey | Authentication Details shows a successful passkey or FIDO2 step for the interactive sign-in. | Enrolled. Method confirmation pending. |
| Procurement User — synced iCloud Keychain passkey on macOS | Record the iCloud Keychain credential selection and capture the matching successful passkey step in **Authentication Details**. Capture the Mac Touch ID prompt if used. | Enrolled. Method confirmation pending. |
| Pilot-only FIDO2 scope, if introduced | After narrowing the broad assignment, the pilot test user can register an allowed passkey. A test user outside the scope is ineligible. | Optional follow-up |

### 7.3 Record a sign-in result

1. Start a new private browser session, select the method under test, and note the test account, application, and time.
2. In the Entra admin center, open **Entra ID → Monitoring & health → Sign-in logs → User sign-ins (interactive)**. Filter to the user and test time.
3. Open the matching event. Record its overall status and the method, result, and result detail in **Authentication Details**. If the event was interrupted, review **Basic info** for the error or interruption reason.
4. Mark the method verified when the event shows the expected authentication step and a successful result. An existing token claim can satisfy an authentication requirement. To verify a fresh credential use, repeat the test in a new session and look for the method itself after the log has finished updating.

[Read a sign-in event](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-sign-in-log-activity-details#authentication-details) · [Interpreting MFA event details](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-mfa-reporting)

## 8. Troubleshooting and rollback

| Symptom | Check |
| --- | --- |
| Authenticator phone sign-in is unavailable | Confirm the user’s pilot membership, the **Any** mode, and registration of the iPhone for the account’s tenant. Open Authenticator to check for a pending request from the current test. |
| Passkey registration is unavailable | Check that FIDO2 is enabled, self-service setup is allowed, and at least one applicable profile allows the provider and key type. Repeat MFA if the registration window has expired. |
| The browser cannot use the iPhone passkey | Verify that the passkey is available in Authenticator and that the client supports cross-device sign-in. For a laptop-to-phone flow, check Bluetooth and internet access on both devices. |
| The Mac does not offer the synced passkey | Check that iCloud Keychain is enabled and the Procurement passkey is available on the Mac. If the browser offers multiple providers, select Apple Passwords. |
| An event is interrupted or the method is missing | Open the individual event and inspect the error or result detail. Allow the authentication steps to finish populating, then retry the intended method in a fresh session if needed. |

[Phone sign-in troubleshooting](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-passwordless-phone#known-issues) · [Passkey troubleshooting](https://learn.microsoft.com/en-us/entra/identity/authentication/passkey-faq) · [Cross-device sign-in](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-sign-in-passkey-authenticator)

Before changing an assignment, record the current profile settings and confirm that the affected test users have a working alternate sign-in method. If a pilot change blocks the expected flow, restore the previous group or profile assignment and retest. To retire a test credential, remove the specific registration from the user’s **Security info** after checking the alternate method. For the iOS Authenticator passkey, also delete the passkey in the Authenticator app. A Temporary Access Pass can help an eligible user enroll a replacement credential during recovery. [Delete an Authenticator passkey](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-register-passkey-authenticator#delete-your-passkey-in-authenticator-for-ios) · [Temporary Access Pass](https://learn.microsoft.com/en-us/entra/identity/authentication/howto-authentication-temporary-access-pass)

## 9. Enterprise rollout

For standard workforce users, use Windows Hello for Business on managed Windows devices or approved passkeys on supported devices. Choose synced passkeys where the provider’s device access and recovery controls meet the organization’s requirements. Use number-matched push or TOTP as transitional MFA where passkey deployment is still underway.

For privileged accounts, provision approved, attested device-bound credentials such as hardware security keys, with a separately enrolled backup. In a licensed tenant, apply an appropriate Conditional Access authentication strength to sensitive resources. Use a custom strength if the resource should accept only specific security key models. [Microsoft deployment guidance](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-plan-prerequisites-phishing-resistant-passwordless-authentication) · [Custom authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strength-advanced-options)

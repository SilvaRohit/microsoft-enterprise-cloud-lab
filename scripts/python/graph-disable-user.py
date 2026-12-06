import os
import json
import msal
import requests
import subprocess
from pathlib import Path

tenant_id = os.environ["TENANT_ID"]
client_id = os.environ["CLIENT_ID"]

base = Path.home() / "entra-lab-certs"

private_key = (base / "enterprise-lab.key").read_text()

thumbprint = subprocess.check_output([
    "openssl", "x509",
    "-in", str(base / "enterprise-lab.crt"),
    "-noout", "-fingerprint", "-sha1"
]).decode().strip().split("=")[1].replace(":", "")

app = msal.ConfidentialClientApplication(
    client_id=client_id,
    authority=f"https://login.microsoftonline.com/{tenant_id}",
    client_credential={
        "private_key": private_key,
        "thumbprint": thumbprint
    }
)

result = app.acquire_token_for_client(
    scopes=["https://graph.microsoft.com/.default"]
)

if "access_token" not in result:
    print(result.get("error_description"))
    exit(1)

headers = {
    "Authorization": f"Bearer {result['access_token']}"
}

user_id = "f6d17580-8978-48da-a3ae-11c8e512adc2"

url = f"https://graph.microsoft.com/v1.0/users/{user_id}"

payload = {
    "accountEnabled": False
}

response = requests.patch(
    url,
    headers=headers,
    json=payload,
    timeout=30
)

print("HTTP Status:", response.status_code)

if response.status_code == 204:
    print("Employee account disabled successfully")
else:
    print(json.dumps(response.json(), indent=2))
if response.status_code == 204:

    revoke_url = f"{url}/revokeSignInSessions"

    revoke_response = requests.post(
        revoke_url,
        headers=headers,
        timeout=30
    )

    print("\nSession Revocation:")
    print("HTTP Status:", revoke_response.status_code)
    print(json.dumps(revoke_response.json(), indent=2))

verification = requests.get(
    url,
    headers=headers,
    params={
        "$select": "displayName,userPrincipalName,accountEnabled"
    },
    timeout=30
)

verification.raise_for_status()

print("\nEmployee Account Status:")
print(json.dumps(verification.json(), indent=2))
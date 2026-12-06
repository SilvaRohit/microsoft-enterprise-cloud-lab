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

url = "https://graph.microsoft.com/v1.0/groups"

params = {
    "$select": "id,displayName",
    "$filter": "startswith(displayName,'SG-')"
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

response.raise_for_status()

groups = response.json()["value"]

for group in groups:

    group_id = group["id"]
    group_name = group["displayName"]

    print(f"\nGroup: {group_name}")
    print("-" * 40)

    members_url = (
        f"https://graph.microsoft.com/v1.0/"
        f"groups/{group_id}/members"
    )

    members_response = requests.get(
        members_url,
        headers=headers,
        params={
            "$select": "id,displayName"
        },
        timeout=30
    )

    members_response.raise_for_status()

    members = members_response.json()["value"]

    print("Total Members:", len(members))

    for member in members:
        print(member["displayName"])
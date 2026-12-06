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

groups = [
    {
        "displayName": "SG-Finance",
        "description": "Finance department security group",
        "mailNickname": "sg-finance"
    },
    {
        "displayName": "SG-Procurement",
        "description": "Procurement department security group",
        "mailNickname": "sg-procurement"
    },
    {
        "displayName": "SG-HR",
        "description": "Human Resources department security group",
        "mailNickname": "sg-hr"
    }
]

for group in groups:

    payload = {
        **group,
        "mailEnabled": False,
        "securityEnabled": True,
        "groupTypes": []
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    print("\nGroup:", group["displayName"])
    print("HTTP Status:", response.status_code)
    print(json.dumps(response.json(), indent=2))
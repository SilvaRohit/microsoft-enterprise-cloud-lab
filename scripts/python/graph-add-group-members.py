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

assignments = [
    {
        "user": "Finance User",
        "user_id": "c0dc6e91-3f8a-485c-9cc7-ef4b35a0c548",
        "group": "SG-Finance",
        "group_id": "a30bc63e-a7ff-4382-989f-34cc6dccc89b"
    },
    {
        "user": "Procurement User",
        "user_id": "86335374-5e93-464b-8466-d9079641ab67",
        "group": "SG-Procurement",
        "group_id": "73839f23-0c5d-440e-a05c-52aa9d5d9eb5"
    },
    {
        "user": "HR User",
        "user_id": "f6d17580-8978-48da-a3ae-11c8e512adc2",
        "group": "SG-HR",
        "group_id": "9b0b673d-c0b4-4d32-80cc-5cef15465b06"
    }
]

for assignment in assignments:

    group_id = assignment["group_id"]
    user_id = assignment["user_id"]

    url = (
        f"https://graph.microsoft.com/v1.0/"
        f"groups/{group_id}/members/$ref"
    )

    payload = {
        "@odata.id": (
            f"https://graph.microsoft.com/v1.0/"
            f"directoryObjects/{user_id}"
        )
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    print(f"\nUser: {assignment['user']}")
    print(f"Group: {assignment['group']}")
    print("HTTP Status:", response.status_code)

    if response.status_code == 204:
        print("Group membership assigned successfully")
    else:
        print(json.dumps(response.json(), indent=2))
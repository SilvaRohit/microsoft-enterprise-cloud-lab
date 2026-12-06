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
group_id = "9b0b673d-c0b4-4d32-80cc-5cef15465b06"

url = (
    f"https://graph.microsoft.com/v1.0/"
    f"groups/{group_id}/members/{user_id}/$ref"
)

response = requests.delete(
    url,
    headers=headers,
    timeout=30
)

print("HTTP Status:", response.status_code)

if response.status_code == 204:
    print("HR User removed from SG-HR successfully")
else:
    print(response.text)
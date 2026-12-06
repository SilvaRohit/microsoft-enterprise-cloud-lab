
import os
import json
import msal
import requests
import subprocess
from pathlib import Path

# Application configuration
tenant_id = os.environ["TENANT_ID"]
client_id = os.environ["CLIENT_ID"]

# Certificate location
base = Path.home() / "entra-lab-certs"

# Load private key
private_key = (base / "enterprise-lab.key").read_text()

# Retrieve certificate thumbprint
thumbprint = subprocess.check_output([
    "openssl", "x509",
    "-in", str(base / "enterprise-lab.crt"),
    "-noout", "-fingerprint", "-sha1"
]).decode().strip().split("=")[1].replace(":", "")

# Initialize MSAL application
app = msal.ConfidentialClientApplication(
    client_id=client_id,
    authority=f"https://login.microsoftonline.com/{tenant_id}",
    client_credential={
        "private_key": private_key,
        "thumbprint": thumbprint
    }
)

# Request OAuth 2.0 access token
result = app.acquire_token_for_client(
    scopes=["https://graph.microsoft.com/.default"]
)

# Verify authentication
if "access_token" in result:
    print("Certificate authentication successful")

    # Retrieve Microsoft Entra ID users
    response = requests.get(
        "https://graph.microsoft.com/v1.0/users",
        headers={
            "Authorization": f"Bearer {result['access_token']}"
        },
        params={
            "$select": "displayName,userPrincipalName,department,accountEnabled"
        },
        timeout=30
    )

    print("HTTP Status:", response.status_code)
    print()

    # Display formatted JSON response
    print(json.dumps(response.json(), indent=2))

else:
    print("Certificate authentication failed")
    print(result.get("error"))
    print(result.get("error_description"))

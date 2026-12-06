import csv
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

def get_all_pages(url, params=None):

    records = []

    while url:

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        records.extend(data.get("value", []))

        url = data.get("@odata.nextLink")

        params = None

    return records


url = "https://graph.microsoft.com/v1.0/users"

params = {
    "$select": (
        "id,displayName,userPrincipalName,"
        "department,jobTitle,officeLocation,"
        "accountEnabled"
    )
}

users = get_all_pages(url, params)

output_file = "employee-directory.csv"

with open(output_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Display Name",
        "Username",
        "Department",
        "Job Title",
        "Office Location",
        "Account Status",
        "Security Groups"
    ])

    for user in users:

        user_id = user["id"]

        groups_url = (
            f"https://graph.microsoft.com/v1.0/"
            f"users/{user_id}/memberOf/microsoft.graph.group"
        )

        groups = get_all_pages(
            groups_url,
            {"$select": "displayName,securityEnabled"}
        )

        group_names = "; ".join(
            group["displayName"]
            for group in groups
            if group.get("securityEnabled")
            and group.get("displayName")
        )

        writer.writerow([
            user.get("displayName"),
            user.get("userPrincipalName"),
            user.get("department"),
            user.get("jobTitle"),
            user.get("officeLocation"),
            "Enabled" if user.get("accountEnabled")
            else "Disabled",
            group_names
        ])

        print("Exported:", user.get("displayName"))

print("\nTotal Users:", len(users))
print("Report saved:", output_file)
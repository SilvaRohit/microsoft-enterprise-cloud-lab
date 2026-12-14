
import requests
from azure.identity import AzureCliCredential
from azure.keyvault.secrets import SecretClient

# Configuration — non-sensitive values
KEY_VAULT_NAME = "kv-dolibarr-erp"

TENANT_ID = "2a55acc0-2076-4f92-a25a-66d3770dca5a"
CLIENT_ID = "1aa92228-83c0-4bb6-8b5c-2104c11bb030"

SCOPE = "api://1665d209-5294-425b-9d56-f0f56dd3871a/.default"

API_URL = "https://apim-tecero-erp.azure-api.net/erp/products"

# Authenticate to Azure Key Vault
credential = AzureCliCredential(tenant_id=TENANT_ID)

vault_client = SecretClient(
    vault_url=f"https://{KEY_VAULT_NAME}.vault.azure.net",
    credential=credential
)

# Retrieve application credentials
client_secret = vault_client.get_secret(
    "erp-api-lab-secret"
).value

subscription_key = vault_client.get_secret(
    "erp-api-client"
).value

print("[OK] Application secrets retrieved from Key Vault")

# Obtain OAuth access token
token_url = (
    f"https://login.microsoftonline.com/"
    f"{TENANT_ID}/oauth2/v2.0/token"
)

token_response = requests.post(
    token_url,
    data={
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": client_secret,
        "scope": SCOPE
    },
    timeout=30
)

token_response.raise_for_status()
access_token = token_response.json()["access_token"]

print("[OK] OAuth access token acquired")

# Call Dolibarr ERP API through APIM
response = requests.get(
    API_URL,
    headers={
        "Authorization": f"Bearer {access_token}",
        "Ocp-Apim-Subscription-Key": subscription_key,
        "Accept": "application/json"
    },
    timeout=30
)

response.raise_for_status()
products = response.json()

print(f"[OK] ERP API response: HTTP {response.status_code}")
print(f"[OK] Total products: {len(products)}")

print("\nERP Product Inventory")
print("-" * 60)

for product in products:
    print(
        f"Product: {product.get('ref')} | "
        f"Name: {product.get('label')} | "
        f"Stock: {product.get('stock_reel')}"
    )

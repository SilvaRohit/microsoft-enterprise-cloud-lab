
$ErrorActionPreference = "Stop"

# Configuration
$VaultName = "kv-dolibarr-erp"
$TenantId = "2a55acc0-2076-4f92-a25a-66d3770dca5a"
$ClientId = "1aa92228-83c0-4bb6-8b5c-2104c11bb030"
$Scope = "api://1665d209-5294-425b-9d56-f0f56dd3871a/.default"
$ApiUrl = "https://apim-tecero-erp.azure-api.net/erp/products"

# Verify Azure authentication
$Context = Get-AzContext

if (-not $Context -or $Context.Tenant.Id -ne $TenantId) {
    Connect-AzAccount -Tenant $TenantId | Out-Null
}

# Retrieve secrets from Azure Key Vault
$ClientSecret = Get-AzKeyVaultSecret `
    -VaultName $VaultName `
    -Name "erp-api-lab-secret" `
    -AsPlainText

$SubscriptionKey = Get-AzKeyVaultSecret `
    -VaultName $VaultName `
    -Name "erp-api-client" `
    -AsPlainText

Write-Host "[OK] Application secrets retrieved from Key Vault" `
    -ForegroundColor Green

# Obtain OAuth access token
$TokenUrl = "https://login.microsoftonline.com/$TenantId/oauth2/v2.0/token"

$TokenResponse = Invoke-RestMethod `
    -Method Post `
    -Uri $TokenUrl `
    -ContentType "application/x-www-form-urlencoded" `
    -Body @{
        grant_type    = "client_credentials"
        client_id     = $ClientId
        client_secret = $ClientSecret
        scope         = $Scope
    }

$AccessToken = $TokenResponse.access_token

Write-Host "[OK] OAuth access token acquired" `
    -ForegroundColor Green

# Call ERP API through APIM
$Headers = @{
    Authorization               = "Bearer $AccessToken"
    "Ocp-Apim-Subscription-Key" = $SubscriptionKey
    Accept                      = "application/json"
}

$Response = Invoke-WebRequest `
    -Method Get `
    -Uri $ApiUrl `
    -Headers $Headers

$Products = $Response.Content | ConvertFrom-Json

Write-Host "[OK] ERP API response: HTTP $($Response.StatusCode)" `
    -ForegroundColor Green

Write-Host "[OK] Total products: $(@($Products).Count)" `
    -ForegroundColor Green

Write-Host "`nERP Product Inventory"

$Products | Select-Object `
    @{Name="ProductCode"; Expression={$_.ref}},
    @{Name="ProductName"; Expression={$_.label}},
    @{Name="Stock"; Expression={$_.stock_reel}} |
    Format-Table -AutoSize

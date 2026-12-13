# Lab 09 — Enterprise Business Process Automation with Azure Logic Apps

## 1. Overview

This lab demonstrates automated inventory monitoring and replenishment reporting using Azure Logic Apps, Microsoft Entra ID, Azure API Management and Azure Blob Storage.

The solution extends the secure Dolibarr ERP integration implemented in Lab 08.

### Technologies Used

- Azure Logic Apps (Consumption)
- Microsoft Entra ID
- System-Assigned Managed Identity
- Azure API Management
- Dolibarr REST API
- Azure Blob Storage REST API
- Azure RBAC
- Microsoft Graph PowerShell

## 2. Solution Architecture

The following architecture diagram illustrates the complete enterprise ERP integration and automation solution, extending Lab 08 with Azure Logic Apps, Managed Identity, automated inventory monitoring and secure report storage in Azure Blob Storage.

![Enterprise ERP Integration and Automation Architecture](../screenshots/integration/lab09-30-enterprise-erp-integration-architecture.png)

### Logical Workflow

```mermaid
flowchart TD
    Schedule["Recurrence Trigger"] --> Logic["Azure Logic Apps"]
    Logic <-->|Managed Identity Token| Entra["Microsoft Entra ID"]
    Logic -->|JWT and Subscription Key| APIM["Azure API Management"]
    APIM <-->|Backend Access Token| Entra
    APIM -->|Managed Identity Token and API Key| ERP["Dolibarr ERP - Azure App Service"]
    ERP --> DB["Private MySQL Flexible Server"]
    APIM -->|ERP JSON Response| Logic
    Logic --> Process["Inventory Data Processing"]
    Process --> Condition{"Low Stock?"}
    Condition -->|Yes| Report["Generate Replenishment Report"]
    Condition -->|No| Sufficient["Stock Sufficient"]
    Report -->|HTTP PUT with Managed Identity| Storage["Azure Blob Storage"]
    Storage --> Download["Downloadable HTML Report"]
```

The Logic App retrieves live ERP inventory data through APIM, evaluates stock levels and generates a downloadable replenishment report when low stock is detected.

## 3. Phase 01 — Logic App Deployment

A Consumption Logic App was deployed within the existing ERP resource group.

| Resource | Configuration |
|---|---|
| Resource group | dolibarr-rg |
| Logic App | logic-dolibarr-erp |
| Hosting plan | Consumption |
| Trigger | Recurrence |
| Authentication | System-assigned Managed Identity |

![Logic App Overview](../screenshots/integration/lab09-01-logic-app-overview.png)

A system-assigned managed identity was enabled for secure service-to-service authentication.

![Logic App Managed Identity](../screenshots/integration/lab09-02-logic-app-managed-identity.png)

## 4. Phase 02 — Managed Identity and API Authorization

The Logic App managed identity was assigned the existing `ERP.API.Access` application role using Microsoft Graph PowerShell.

```powershell
$logic = Get-MgServicePrincipal `
  -Filter "displayName eq 'logic-dolibarr-erp'"

$erp = Get-MgServicePrincipal `
  -Filter "appId eq '<ERP-APPLICATION-ID>'"

$role = $erp.AppRoles |
  Where-Object {$_.Value -eq "ERP.API.Access"}

New-MgServicePrincipalAppRoleAssignment `
  -ServicePrincipalId $logic.Id `
  -PrincipalId $logic.Id `
  -ResourceId $erp.Id `
  -AppRoleId $role.Id
```

Verify the role assignment:

```powershell
Get-MgServicePrincipalAppRoleAssignment `
  -ServicePrincipalId $logic.Id |
  Format-Table PrincipalDisplayName, ResourceDisplayName, AppRoleId
```

![ERP Role Assignment](../screenshots/integration/lab09-03.1-logic-app-erp-role-assignment.png)

![ERP Role Assignment Verification](../screenshots/integration/lab09-03.2-logic-app-erp-role-assignment.png)

A dedicated APIM subscription was created for the Logic App.

![Logic App APIM Subscription](../screenshots/integration/lab09-04-logic-app-apim-subscription.png)

The existing APIM security policies were reused without requiring a separate client secret for Entra authentication.

## 5. Phase 03 — Secure ERP API Integration

A Recurrence trigger was configured to support scheduled inventory monitoring.

![Recurrence Trigger](../screenshots/integration/lab09-05-recurrence-trigger.png)

The built-in HTTP action retrieves product information through the existing API gateway.

| Setting | Value |
|---|---|
| Method | GET |
| Endpoint | https://apim-tecero-erp.azure-api.net/erp/products |
| Authentication | Managed Identity |
| Identity | System-assigned |
| Audience | api://ERP-APPLICATION-ID |
| Subscription header | Ocp-Apim-Subscription-Key |

![HTTP Configuration](../screenshots/integration/lab09-06.1-http-managed-identity.png)

![HTTP Managed Identity Authentication](../screenshots/integration/lab09-06.2-http-managed-identity.png)

### Authentication Flow

1. Logic Apps obtains an Entra access token using its managed identity.
2. APIM validates the JWT, application role and subscription key.
3. APIM obtains a separate backend token using its own managed identity.
4. APIM injects the Dolibarr API key and forwards the request.
5. Dolibarr returns product data in JSON format.

![Successful ERP API Response](../screenshots/integration/lab09-07-successful-erp-api-response.png)

![Logic App Run History](../screenshots/integration/lab09-08-logic-app-run-history.png)

## 6. Phase 04 — JSON Parsing and Data Transformation

The Parse JSON action processes the live HTTP response.

**Content expression:**

```text
body('HTTP')
```

![Parse ERP Products](../screenshots/integration/lab09-09-parse-erp-products.png)

A Select action transforms the ERP response into structured business data.

| Output field | Expression |
|---|---|
| ProductCode | item()?['ref'] |
| ProductName | item()?['label'] |
| SellingPrice | item()?['price'] |
| ProductID | item()?['id'] |

![Product Data Transformation](../screenshots/integration/lab09-10-product-data-transformation.png)

![Product Transformation Output](../screenshots/integration/lab09-11-product-transformation-output.png)

The total number of product records is calculated using:

```text
length(body('Parse_ERP_Products'))
```

![Product Count Output](../screenshots/integration/lab09-12-product-count-output.png)

![Successful Product Workflow](../screenshots/integration/lab09-13-successful-product-workflow.png)

## 7. Phase 05 — Automated Inventory Monitoring and Reporting

### 7.1 Business Scenario

The existing ERP product from Lab 08 was used to demonstrate inventory monitoring and procurement automation.

| Parameter | Value |
|---|---|
| Product | Dell Latitude 5450 Business Laptop |
| Product code | IT-LAP-001 |
| Warehouse | WH-BKK-01 |
| Physical stock | 7 units |
| Normal alert threshold | 2 units |
| Test alert threshold | 8 units |
| Desired stock | 10 units |
| Unit cost | USD 850 |

![ERP Inventory Configuration](../screenshots/integration/lab09-14-erp-inventory-configuration.png)

### 7.2 Inventory Data Transformation

The JSON schema and Select action were extended to include inventory and purchasing information.

| Output field | ERP source field |
|---|---|
| PhysicalStock | stock_reel |
| AlertThreshold | seuil_stock_alerte |
| DesiredStock | desiredstock |
| CostPrice | cost_price |

Numeric values are converted using the `float()` function before performing comparisons and calculations.

![Inventory Data Transformation](../screenshots/integration/lab09-15-inventory-data-transformation.png)

### 7.3 Low-Stock Detection

A Filter array action identifies products with physical stock below the ERP-configured alert threshold.

**From:**

```text
body('Select_Product_Information')
```

**Filter expression:**

```text
@less(item()?['PhysicalStock'], item()?['AlertThreshold'])
```

![Low Stock Filter](../screenshots/integration/lab09-16-low-stock-filter.png)

A Condition action checks whether any low-stock products exist.

```text
length(body('Filter_Low_Stock_Products'))
```

The condition evaluates to True when the result is greater than zero.

![Inventory Condition](../screenshots/integration/lab09-17-inventory-condition.png)

### 7.4 Inventory Condition Testing

**Normal stock scenario**

Physical stock of 7 units is above the normal alert threshold of 2 units. The workflow follows the False branch.

![Stock Sufficient Result](../screenshots/integration/lab09-18-stock-sufficient-result.png)

**Low-stock scenario**

The alert threshold was temporarily increased to 8 units to validate low-stock detection.

![Low Stock Filter Result](../screenshots/integration/lab09-19.1-low-stock-filter-result.png)

![Filtered Inventory Data](../screenshots/integration/lab09-19.2-low-stock-filter-result.png)

The workflow follows the True branch and generates a low-stock alert.

![Low Stock Alert Result](../screenshots/integration/lab09-20-low-stock-alert-result.png)

### 7.5 Replenishment Calculation

A Select action named `Generate Replenishment Data` calculates the recommended purchase quantity and estimated purchasing cost.

**Recommended quantity:**

```text
max(0, sub(item()?['DesiredStock'], item()?['PhysicalStock']))
```

**Estimated purchase cost:**

```text
mul(
  max(0, sub(item()?['DesiredStock'], item()?['PhysicalStock'])),
  item()?['CostPrice']
)
```

![Replenishment Data Configuration](../screenshots/integration/lab09-21-replenishment-data-configuration.png)

The workflow successfully calculated the following results:

| Business metric | Result |
|---|---:|
| Current stock | 7 |
| Desired stock | 10 |
| Recommended purchase quantity | 3 |
| Unit cost | USD 850 |
| Estimated purchase cost | USD 2,550 |

![Replenishment Calculation Result](../screenshots/integration/lab09-22-replenishment-calculation-result.png)

### 7.6 HTML Report Generation

The Create HTML table action converts the replenishment data into an HTML business report.

**From:**

```text
body('Generate_Replenishment_Data')
```

![Inventory HTML Report](../screenshots/integration/lab09-23-inventory-html-report.png)

![Inventory Monitoring Workflow](../screenshots/integration/lab09-24-inventory-monitoring-workflow.png)

### 7.7 Azure Blob Storage Integration

The generated report is stored in a private Azure Blob Storage container.

| Setting | Configuration |
|---|---|
| Storage account | dolibarrerp2026 |
| Container | inventory-reports |
| Anonymous access | Disabled |
| Authentication | Managed Identity |
| RBAC role | Storage Blob Data Contributor |
| Role scope | Container |

![Inventory Report Container](../screenshots/integration/lab09-25-inventory-report-container.png)

![Storage Managed Identity Role](../screenshots/integration/lab09-26-storage-managed-identity-role.png)

The built-in HTTP action uploads the report directly using the Azure Blob Storage REST API.

**Method:** PUT

**URI expression:**

```text
concat(
  'https://dolibarrerp2026.blob.core.windows.net/inventory-reports/Inventory-Report-',
  formatDateTime(utcNow(),'yyyy-MM-dd-HHmmss'),
  '.html'
)
```

**HTTP headers:**

| Header | Value |
|---|---|
| x-ms-version | 2023-11-03 |
| x-ms-blob-type | BlockBlob |
| Content-Type | text/html; charset=utf-8 |

**Body expression:**

```text
body('Create_Inventory_Report')
```

**Authentication:**

| Setting | Value |
|---|---|
| Authentication type | Managed Identity |
| Identity | System-assigned |
| Audience | https://storage.azure.com/ |
| Allow chunking | Disabled |

![Save Inventory Report Configuration](../screenshots/integration/lab09-27-save-inventory-report-configuration.png)

The report upload successfully returned `201 Created`.

![Successful Report Storage](../screenshots/integration/lab09-28-successful-report-storage.png.png)

The generated HTML report can be downloaded from Azure Blob Storage and opened in a browser.

![Downloaded Inventory Report](../screenshots/integration/lab09-29-downloaded-inventory-report.png.png)

## 8. Troubleshooting and Lessons Learned

| Issue | Resolution |
|---|---|
| Device code authentication blocked | Used interactive Microsoft Graph authentication while retaining Security Defaults. |
| JSON schema validation failed | Simplified the schema to match the ERP response. |
| Outdated inventory data | Configured Parse JSON to use the live HTTP response body. |
| Invalid numeric conversion | Identified missing stock values in non-stockable service records. |
| Null cost price during calculation | Corrected the output field name from Cost to CostPrice. |
| Empty HTML blob | Ensured the HTTP request included the report body. |
| InvalidProtocolResponse during upload | Disabled HTTP content chunking to use a single Put Blob request. |

## 9. Security and Future Improvements

The implementation uses separate managed identity access tokens for ERP API access and Azure Storage access.

Storage permissions are restricted to the report container, and storage account access keys are not required by the workflow.

Future improvements include:

- Azure Key Vault integration for the APIM subscription key.
- Input validation and exclusion of non-stockable products.
- Workflow exception handling and failure notifications.
- Report retention and lifecycle management.
- Automated sales and financial reporting.
- Secure write operations for purchase order automation.
- Infrastructure deployment using Terraform.

## 10. Conclusion

This lab demonstrates end-to-end enterprise business process automation using an existing ERP system and Microsoft Azure.

The completed workflow supports:

- Scheduled ERP inventory monitoring.
- Secure API integration using Managed Identity.
- Dynamic JSON processing and conditional business logic.
- Automated replenishment quantity and cost calculations.
- HTML business report generation.
- Secure report storage and download using Azure Blob Storage.

The implementation generates purchasing recommendations without automatically creating purchase orders.

It provides a foundation for further enterprise automation across procurement, inventory, sales and finance.
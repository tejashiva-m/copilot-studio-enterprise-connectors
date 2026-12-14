// Azure infrastructure for the connector backend (demo template).
// Provisions: App Service plan + Linux Web App (FastAPI/uvicorn),
// Key Vault, Application Insights, and a system-assigned managed
// identity with Key Vault RBAC. Parameters only — no secrets in code.
// NOTE: uncompiled in this repo (no Azure CLI in the authoring
// environment). Validate with `az bicep build --file infra/main.bicep`
// and review before any deployment.

@description('Base name prefix for resources, e.g. copilot-connectors')
param namePrefix string = 'copilot-connectors'

@description('Azure region for all resources')
param location string = resourceGroup().location

@description('App Service plan SKU')
param planSku string = 'B1'

@description('Entra ID application ID URI the backend expects as token audience')
param expectedAudience string = 'api://copilot-enterprise-connectors'

var webAppName = '${namePrefix}-api'
var keyVaultName = take('${replace(namePrefix, '-', '')}kv${uniqueString(resourceGroup().id)}', 24)

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: '${namePrefix}-insights'
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
  }
}

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: '${namePrefix}-plan'
  location: location
  kind: 'linux'
  sku: {
    name: planSku
  }
  properties: {
    reserved: true
  }
}

resource webApp 'Microsoft.Web/sites@2023-12-01' = {
  name: webAppName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      appCommandLine: 'uvicorn backend.app:app --host 0.0.0.0 --port 8000'
      appSettings: [
        {
          name: 'DEMO_MODE'
          value: 'false'
        }
        {
          name: 'ENTRA_EXPECTED_AUDIENCE'
          value: expectedAudience
        }
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: appInsights.properties.ConnectionString
        }
        {
          name: 'KEY_VAULT_URI'
          value: keyVault.properties.vaultUri
        }
      ]
    }
  }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: keyVaultName
  location: location
  properties: {
    sku: {
      family: 'A'
      name: 'standard'
    }
    tenantId: subscription().tenantId
    enableRbacAuthorization: true
    enableSoftDelete: true
  }
}

// Key Vault Secrets User (read secrets) for the web app's managed identity.
resource kvRoleAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(keyVault.id, webApp.id, '4633458b-17de-408a-b874-0445c86b69e6')
  scope: keyVault
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      '4633458b-17de-408a-b874-0445c86b69e6'
    )
    principalId: webApp.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

output webAppUrl string = 'https://${webApp.properties.defaultHostName}'
output keyVaultUri string = keyVault.properties.vaultUri

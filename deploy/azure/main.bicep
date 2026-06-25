param location string = resourceGroup().location
param imageName string = 'ghcr.io/your-org/fastapi-app:latest'
param secretKey string

resource containerEnv 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: 'fastapi-env'
  location: location
  properties: {}
}

resource api 'Microsoft.App/containerApps@2023-05-01' = {
  name: 'fastapi-api'
  location: location
  properties: {
    managedEnvironmentId: containerEnv.id
    configuration: {
      ingress: { external: true, targetPort: 8000 }
      secrets: [{ name: 'secret-key', value: secretKey }]
    }
    template: {
      containers: [{
        name: 'api'
        image: imageName
        resources: { cpu: '0.5', memory: '1Gi' }
        env: [
          { name: 'ENVIRONMENT', value: 'production' }
          { name: 'SECRET_KEY', secretRef: 'secret-key' }
          { name: 'DOCS_ENABLED', value: 'false' }
        ]
      }]
      scale: { minReplicas: 1, maxReplicas: 10 }
    }
  }
}

output apiUrl string = api.properties.configuration.ingress.fqdn

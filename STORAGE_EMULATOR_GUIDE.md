# Connecting to Azure Storage Emulator with Azure Storage Explorer

## 🔧 Current Status
✅ Azure Storage Emulator is running:
- Blob Endpoint: http://127.0.0.1:10000/
- Queue Endpoint: http://127.0.0.1:10001/
- Table Endpoint: http://127.0.0.1:10002/

## 📱 Method 1: Azure Storage Explorer (Recommended)

### Step 1: Download and Install
1. Download **Microsoft Azure Storage Explorer** from: https://azure.microsoft.com/features/storage-explorer/
2. Install and launch the application

### Step 2: Connect to Local Emulator
1. Open Azure Storage Explorer
2. Click **"Add an account"** or the **plug icon** in the left panel
3. Select **"Attach to a local emulator"**
4. Choose **"Default ports (HTTP)"** (recommended)
5. Connection settings should be:
   - **Display name**: Local Storage Emulator
   - **Blob endpoint**: http://127.0.0.1:10000/
   - **Queue endpoint**: http://127.0.0.1:10001/
   - **Table endpoint**: http://127.0.0.1:10002/
6. Click **"Connect"**

### Step 3: Navigate to Resources
Once connected, you'll see:
```
📁 Storage Accounts
  └── 📁 (Emulator - Default Ports) (Key)
      ├── 📁 Blob Containers
      ├── 📁 Queues  
      └── 📁 Tables
```

## 🎯 Creating Test Resources Locally

The storage emulator starts empty, so you need to create the queue and container for testing.

### Option A: Using Azure Storage Explorer GUI
1. **Create Container**:
   - Right-click **"Blob Containers"**
   - Select **"Create Blob Container"**
   - Name: `report-data`
   - Access level: **Private**

2. **Create Queue**:
   - Right-click **"Queues"**
   - Select **"Create Queue"**
   - Name: `processing-queue`

### Option B: Using Azure CLI (Local Emulator)
```powershell
# Set connection string for local emulator
$env:AZURE_STORAGE_CONNECTION_STRING = "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;"

# Create container
az storage container create --name report-data --connection-string $env:AZURE_STORAGE_CONNECTION_STRING

# Create queue  
az storage queue create --name processing-queue --connection-string $env:AZURE_STORAGE_CONNECTION_STRING

# Verify creation
az storage container list --connection-string $env:AZURE_STORAGE_CONNECTION_STRING
az storage queue list --connection-string $env:AZURE_STORAGE_CONNECTION_STRING
```

## 🔄 Testing with Local Emulator

### Update local.settings.json for Emulator
Your functions can use the storage emulator by updating the connection string:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AZURE_STORAGE_ACCOUNT_NAME": "devstoreaccount1",
    "AZURE_STORAGE_CONNECTION_STRING": "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;"
  }
}
```

### Create Local Test Version of Functions
For complete local testing with the emulator, you can create versions that use connection strings instead of managed identity.

## 🎯 What You'll See in Storage Explorer

### After Creating Resources:
```
📁 (Emulator - Default Ports) (Key)
├── 📁 Blob Containers
│   └── 📄 report-data
├── 📁 Queues
│   └── 📄 processing-queue
└── 📁 Tables
```

### During Testing:
- **Blob Container**: You'll see uploaded Excel files
- **Queue**: You'll see messages with content like "report-ready"
- **Real-time Updates**: Storage Explorer refreshes automatically

## 🚀 Alternative: Azurite (Modern Emulator)

Microsoft recommends **Azurite** as the newer storage emulator:

### Install Azurite
```powershell
npm install -g azurite
```

### Start Azurite
```powershell
azurite --silent --location c:\azurite --debug c:\azurite\debug.log
```

### Connection String for Azurite
```
DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;
```

## 📋 Quick Verification Steps

1. ✅ **Storage Emulator Running**: Confirmed above
2. ⏳ **Install Azure Storage Explorer**: Download from Microsoft
3. ⏳ **Connect to Emulator**: Follow connection steps above
4. ⏳ **Create Resources**: Add queue and container
5. ⏳ **Test Functions**: Run with emulator connection string

## 🎉 Benefits of Local Testing

- **No Azure costs** for development
- **Fast iteration** without network delays  
- **Full control** over test data
- **Offline development** capability
- **Easy debugging** with local tools

Would you like me to help you set up the connection string for local testing or create the resources in the emulator?

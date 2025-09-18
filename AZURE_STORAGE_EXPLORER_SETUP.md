# 🔍 How to View Queue and Container in Azure Storage Explorer

## ✅ Current Status: Storage Emulator is Running!
- **Blob Endpoint**: http://127.0.0.1:10000/
- **Queue Endpoint**: http://127.0.0.1:10001/
- **Table Endpoint**: http://127.0.0.1:10002/

## 📱 Step-by-Step: Connect Azure Storage Explorer to Local Emulator

### Step 1: Download Azure Storage Explorer
1. Go to: https://azure.microsoft.com/features/storage-explorer/
2. Download and install **Microsoft Azure Storage Explorer**
3. Launch the application

### Step 2: Connect to Local Storage Emulator
1. **Open Azure Storage Explorer**
2. **Click the connection icon** (plug icon) in the left sidebar OR click **"Connect to Azure storage"**
3. **Select**: "Attach to a local emulator"
4. **Choose**: "Default ports (HTTP)" 
5. **Enter connection details**:
   - **Display name**: `Local Storage Emulator`
   - **Blob endpoint**: `http://127.0.0.1:10000/`
   - **Queue endpoint**: `http://127.0.0.1:10001/`
   - **Table endpoint**: `http://127.0.0.1:10002/`
6. **Click "Connect"**

### Step 3: Navigate to Your Resources
Once connected, you'll see in the left panel:
```
📁 Storage Accounts
  └── 📁 (Emulator - Default Ports) (Key)
      ├── 📁 Blob Containers
      ├── 📁 Queues  
      └── 📁 Tables
```

### Step 4: Create Required Resources
Right-click to create:
1. **Blob Container**: 
   - Right-click "Blob Containers" → "Create Blob Container"
   - Name: `report-data`
   - Access level: Private

2. **Queue**: 
   - Right-click "Queues" → "Create Queue" 
   - Name: `processing-queue`

## 🎯 What You'll See During Testing

### Initial Setup:
```
📁 (Emulator - Default Ports) (Key)
├── 📁 Blob Containers
│   └── 📄 report-data (empty)
├── 📁 Queues
│   └── 📄 processing-queue (0 messages)
```

### After Function Execution:
```
📁 (Emulator - Default Ports) (Key)
├── 📁 Blob Containers
│   └── 📄 report-data
│       └── 📄 report.xlsx (uploaded file)
├── 📁 Queues
│   └── 📄 processing-queue (1 message)
│       └── 💬 "report-ready" message
```

## 🔄 Alternative: Test with Local Connection String

If you want to test your functions with the local emulator instead of Azure Storage:

### Update local.settings.json
```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

### Modify Functions to Use Connection String (Optional)
Create a local test version that uses connection strings instead of managed identity for complete local testing.

## 🚀 Benefits of Local Testing with Storage Explorer

1. **Real-time Monitoring**: See queues and blobs update instantly
2. **Message Inspection**: View actual queue message content
3. **Blob Management**: Upload/download test files
4. **No Azure Costs**: Test locally without charges
5. **Offline Development**: Work without internet connection

## 📸 What to Look For

### Queue Messages:
- **Message Count**: Shows in queue properties
- **Message Content**: "report-ready" or similar
- **Timestamp**: When message was added
- **Visibility**: Message processing status

### Blob Container:
- **File Name**: report.xlsx or similar
- **File Size**: Size of uploaded Excel file
- **Last Modified**: When file was uploaded
- **Content Type**: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet

## 🔧 Troubleshooting

### If Connection Fails:
1. **Check Emulator Status**: Ensure it's running
2. **Verify Endpoints**: Use exact URLs shown above
3. **Restart Emulator**: Stop and start if needed
4. **Check Firewall**: Allow local connections

### If Resources Don't Appear:
1. **Refresh Storage Explorer**: F5 or right-click → Refresh
2. **Check Connection**: Verify you're connected to emulator, not Azure
3. **Create Manually**: Use right-click to create queue/container
4. **Run Functions**: Execute to generate resources

## 🎉 Next Steps

1. **Install Azure Storage Explorer** ← Start here!
2. **Connect to local emulator** using steps above
3. **Create queue and container** manually
4. **Run your functions** and watch the resources populate
5. **Monitor in real-time** as messages and blobs are created

**You'll be able to see exactly what your functions are doing locally!** 🔍

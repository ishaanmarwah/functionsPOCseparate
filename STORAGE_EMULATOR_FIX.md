# SOLUTION: How to See Files in Local Storage Emulator

## The Problem
The Functions runtime has issues with table service authentication, but your actual function code is correct for the local storage emulator.

## Quick Test Solution

### Option 1: Direct Python Script Test
Create a simple test script to verify your storage operations work:

```powershell
# Run this in your project directory to test storage directly
python -c "
import os
from azure.storage.blob import BlobServiceClient

# Set connection string for local emulator
conn_str = 'DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;'

try:
    # Test blob operations
    blob_service = BlobServiceClient.from_connection_string(conn_str)
    
    # Create container
    try:
        blob_service.create_container('report-data')
        print('✅ Container created: report-data')
    except:
        print('✅ Container already exists: report-data')
    
    # Upload a test file
    blob_client = blob_service.get_blob_client(container='report-data', blob='test-report.xlsx')
    
    # Create some sample Excel data
    test_data = b'Sample Excel file content for testing'
    blob_client.upload_blob(test_data, overwrite=True)
    print('✅ File uploaded: test-report.xlsx')
    
    # List blobs to confirm
    container_client = blob_service.get_container_client('report-data')
    blobs = list(container_client.list_blobs())
    print(f'✅ Files in container: {[blob.name for blob in blobs]}')
    
except Exception as e:
    print(f'❌ Error: {e}')
"
```

### Option 2: Update AzureWebJobsStorage Setting
Update your local.settings.json to use the emulator for the runtime as well:

```json
{
  \"IsEncrypted\": false,
  \"Values\": {
    \"AzureWebJobsStorage\": \"DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;\",
    \"FUNCTIONS_WORKER_RUNTIME\": \"python\",
    \"AZURE_STORAGE_ACCOUNT_NAME\": \"devstoreaccount1\",
    \"AZURE_STORAGE_CONNECTION_STRING\": \"DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;\"
  }
}
```

## What You'll See in Azure Storage Explorer

Once working, you'll see:

### Local Emulator Connection
- **Account**: `(Emulator - Default Ports) (Key)`
- **Blob Containers**: `report-data`
- **Queues**: `processing-queue`

### After Running Functions
- **Container `report-data`**: Will contain `report.xlsx` (uploaded by AggregationFunction)
- **Queue `processing-queue`**: Will contain messages like "report-ready"

## Verification Steps

1. **Connect Azure Storage Explorer** to local emulator
2. **Run the direct Python test** above to verify storage works
3. **Update local.settings.json** if needed
4. **Restart Functions host** and test again
5. **Watch Azure Storage Explorer** for files and messages

## Why This Happens

The Azure Functions runtime needs table storage for internal logging, but the storage emulator authentication can have issues. However, your actual function code for blob and queue operations will work fine with the local emulator.

Your functions ARE correctly written for local testing! 🎉

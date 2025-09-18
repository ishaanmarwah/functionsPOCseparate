# 🚀 Azure Functions Demo Script - Complete Flow

## 📋 Prerequisites Setup Commands

### 1. Stop Any Running Functions
```powershell
# Stop any running func processes
Get-Process -Name "func" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
taskkill /F /IM func.exe 2>$null
```

### 2. Start Azure Storage Emulator
```powershell
# Start the storage emulator
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" start

# Check status
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" status
```

### 3. Set Local Environment Variables
```powershell
# Set connection string for local emulator (for CLI commands)
$env:AZURE_STORAGE_CONNECTION_STRING = "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;"
```

### 4. Create Required Storage Resources (Using REST API)
```powershell
# Create blob container using REST API
$headers = @{
    'x-ms-version' = '2019-12-12'
    'x-ms-date' = [DateTime]::UtcNow.ToString('R')
}
try {
    Invoke-RestMethod -Uri "http://127.0.0.1:10000/devstoreaccount1/report-data?restype=container" -Method PUT -Headers $headers
    Write-Host "✅ Created blob container: report-data" -ForegroundColor Green
} catch {
    Write-Host "⚠️ Container might already exist or will be created by functions" -ForegroundColor Yellow
}

# Create queue using REST API  
try {
    Invoke-RestMethod -Uri "http://127.0.0.1:10001/devstoreaccount1/processing-queue" -Method PUT -Headers $headers
    Write-Host "✅ Created queue: processing-queue" -ForegroundColor Green
} catch {
    Write-Host "⚠️ Queue might already exist or will be created by functions" -ForegroundColor Yellow
}
```

## 🎯 Demo Flow Commands

### Step 1: Start Functions Host
```powershell
# Navigate to project directory
cd "c:\Users\ishaanmarwah\source\repos\AME\functionsPOCseparate"

# Start Functions host with verbose logging
func host start --verbose
```

### Step 2: Test Individual Functions (New Terminal/Tab)
```powershell
# Test AggregationFunction (Upload file + Send queue message)
Write-Host "🔄 Testing AggregationFunction..." -ForegroundColor Cyan
$response = Invoke-RestMethod -Uri "http://localhost:7071/api/AggregationFunction" -Method GET
Write-Host "Response: $response" -ForegroundColor Green

# Wait a moment
Start-Sleep 2

# Test PresentationFunction (Process data)  
Write-Host "🔄 Testing PresentationFunction..." -ForegroundColor Cyan
$response = Invoke-RestMethod -Uri "http://localhost:7071/api/PresentationFunction" -Method GET
Write-Host "Response: $response" -ForegroundColor Green

# Wait a moment
Start-Sleep 2

# Test ReportingFunction (Generate report)
Write-Host "🔄 Testing ReportingFunction..." -ForegroundColor Cyan
$response = Invoke-RestMethod -Uri "http://localhost:7071/api/ReportingFunction" -Method GET  
Write-Host "Response: $response" -ForegroundColor Green
```

### Step 3: Monitor Storage Resources
```powershell
# Check blob container contents
Write-Host "📁 Checking blob container contents..." -ForegroundColor Yellow
try {
    $blobs = Invoke-RestMethod -Uri "http://127.0.0.1:10000/devstoreaccount1/report-data?restype=container&comp=list" -Method GET
    Write-Host "Blob container contents: $blobs" -ForegroundColor Green
} catch {
    Write-Host "Unable to list blobs via REST API - use Azure Storage Explorer" -ForegroundColor Yellow
}

# Check queue messages  
Write-Host "📨 Checking queue messages..." -ForegroundColor Yellow
try {
    $messages = Invoke-RestMethod -Uri "http://127.0.0.1:10001/devstoreaccount1/processing-queue/messages" -Method GET
    Write-Host "Queue messages: $messages" -ForegroundColor Green
} catch {
    Write-Host "Unable to list messages via REST API - use Azure Storage Explorer" -ForegroundColor Yellow
}
```

### Step 4: Complete End-to-End Flow Test
```powershell
Write-Host "🚀 Running Complete End-to-End Flow..." -ForegroundColor Magenta

# 1. Trigger AggregationFunction (simulates file upload + queue message)
Write-Host "1️⃣ Triggering AggregationFunction (Upload + Queue)..." -ForegroundColor Cyan
$aggResponse = Invoke-RestMethod -Uri "http://localhost:7071/api/AggregationFunction" -Method GET -TimeoutSec 30
Write-Host "   Result: $aggResponse" -ForegroundColor White

Start-Sleep 3

# 2. Trigger ReportingFunction (simulates queue trigger + report generation)  
Write-Host "2️⃣ Triggering ReportingFunction (Report Generation)..." -ForegroundColor Cyan
$reportResponse = Invoke-RestMethod -Uri "http://localhost:7071/api/ReportingFunction" -Method GET -TimeoutSec 30
Write-Host "   Result: $reportResponse" -ForegroundColor White

Write-Host "🎉 End-to-End Flow Complete!" -ForegroundColor Green
```

## 🔍 Monitoring Commands (Separate Terminal)

### Real-time Function Logs Monitoring
```powershell
# Watch Functions host output for real-time logs
# (Run this in the same terminal where func host start is running)
```

### Storage Explorer Alternative Commands
```powershell
# If you have Azure Storage Explorer connected to local emulator:
# 1. Open Azure Storage Explorer
# 2. Connect to Local Emulator (Default Ports HTTP)
# 3. Navigate to:
#    - (Emulator - Default Ports) > Blob Containers > report-data
#    - (Emulator - Default Ports) > Queues > processing-queue
# 4. Refresh to see real-time updates
```

## 📊 Verification Commands

### Check Function Endpoints
```powershell
# Verify all endpoints are accessible
$endpoints = @(
    "http://localhost:7071/api/AggregationFunction",
    "http://localhost:7071/api/PresentationFunction", 
    "http://localhost:7071/api/ReportingFunction"
)

foreach ($endpoint in $endpoints) {
    try {
        $response = Invoke-WebRequest -Uri $endpoint -Method GET -TimeoutSec 10
        Write-Host "✅ $endpoint - Status: $($response.StatusCode)" -ForegroundColor Green
    } catch {
        Write-Host "❌ $endpoint - Error: $($_.Exception.Message)" -ForegroundColor Red
    }
}
```

### Check Storage Emulator Status
```powershell
# Verify storage emulator is running
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" status

# Check endpoints accessibility
$storageEndpoints = @{
    "Blob" = "http://127.0.0.1:10000/"
    "Queue" = "http://127.0.0.1:10001/"
    "Table" = "http://127.0.0.1:10002/"
}

foreach ($service in $storageEndpoints.Keys) {
    try {
        $response = Invoke-WebRequest -Uri $storageEndpoints[$service] -Method GET -TimeoutSec 5
        Write-Host "✅ $service Service - Status: $($response.StatusCode)" -ForegroundColor Green
    } catch {
        Write-Host "⚠️ $service Service - $($_.Exception.Message)" -ForegroundColor Yellow
    }
}
```

## 🎬 Demo Presentation Script

### Opening Statement
```
"Today I'll demonstrate a complete Azure Functions workflow that processes Excel files and generates reports using a queue-based architecture."
```

### Demo Flow Narration
```
1. "First, let me start the Azure Functions host locally..."
   → Run: func host start --verbose

2. "Our architecture consists of three functions:
   - AggregationFunction: Uploads files and sends queue messages
   - PresentationFunction: Processes Excel data and returns statistics  
   - ReportingFunction: Generates reports based on processed data"

3. "Let me trigger the AggregationFunction to simulate a file upload..."
   → Run: Invoke-RestMethod -Uri "http://localhost:7071/api/AggregationFunction" -Method GET

4. "Now the ReportingFunction will process the queue message and generate a report..."
   → Run: Invoke-RestMethod -Uri "http://localhost:7071/api/ReportingFunction" -Method GET

5. "You can see in the logs how each function executes and communicates with the others..."
   → Point to console output

6. "In a production environment, this would work with Azure Storage, but locally we're using the storage emulator for testing."
```

### Closing Statement
```
"This demonstrates a complete serverless architecture using Azure Functions with queue-based processing, file handling, and inter-function communication."
```

## 🛠️ Troubleshooting Commands

### If Functions Won't Start
```powershell
# Kill any lingering processes
Get-Process -Name "func" -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process -Name "dotnet" -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -like "*func*"} | Stop-Process -Force

# Check if port is in use
netstat -ano | findstr :7071
```

### If Storage Emulator Issues
```powershell
# Stop and restart storage emulator
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" stop
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" start
```

### If Connection Issues
```powershell
# Test local connections
Test-NetConnection -ComputerName 127.0.0.1 -Port 7071 -InformationLevel Detailed
Test-NetConnection -ComputerName 127.0.0.1 -Port 10000 -InformationLevel Detailed
Test-NetConnection -ComputerName 127.0.0.1 -Port 10001 -InformationLevel Detailed
```

## 📝 Notes for Demo

- **Expected Behavior**: Functions will execute successfully but may show storage permission errors (this is normal for local development)
- **Success Indicators**: Functions load, HTTP endpoints respond, logs show execution details
- **Demo Duration**: Approximately 5-10 minutes for complete flow
- **Key Points**: Serverless architecture, queue-based processing, local development capabilities

## 🎯 Success Criteria

✅ Functions host starts successfully  
✅ All 3 functions load without errors  
✅ HTTP endpoints are accessible  
✅ Functions execute and return responses  
✅ Inter-function communication works  
✅ Logs show complete execution flow  
✅ Storage emulator is running and accessible

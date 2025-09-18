# 🔧 STORAGE EMULATOR DEMO - Complete Commands

## Prerequisites (Run First)
```powershell
# 1. Ensure Storage Emulator is running
& "C:\Program Files (x86)\Microsoft SDKs\Azure\Storage Emulator\AzureStorageEmulator.exe" start

# 2. Navigate to project directory
cd "c:\Users\ishaanmarwah\source\repos\AME\functionsPOCseparate"

# 3. Stop any running func processes
Get-Process -Name "func" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
```

## Step 1: Start Functions Host
```powershell
# Start Functions with local storage emulator
func host start --verbose
```

## Step 2: Test Complete Workflow (New Terminal)
```powershell
cd "c:\Users\ishaanmarwah\source\repos\AME\functionsPOCseparate"

Write-Host "🔧 TESTING WITH LOCAL STORAGE EMULATOR" -ForegroundColor Magenta
Write-Host "=====================================" -ForegroundColor Cyan

# Test AggregationFunction - This should create files in the emulator
Write-Host ""
Write-Host "1️⃣ Testing AggregationFunction (Upload to Local Emulator)..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:7071/api/AggregationFunction" -Method GET -TimeoutSec 30
    Write-Host "✅ Response: $response" -ForegroundColor Green
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check Functions host logs for details" -ForegroundColor Yellow
}

Start-Sleep 3

# Test PresentationFunction - This should read files from the emulator  
Write-Host ""
Write-Host "2️⃣ Testing PresentationFunction (Read from Local Emulator)..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:7071/api/PresentationFunction" -Method GET -TimeoutSec 30
    Write-Host "✅ Response: $response" -ForegroundColor Green
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check Functions host logs for details" -ForegroundColor Yellow
}

Start-Sleep 3

# Test ReportingFunction - This should demonstrate the complete workflow
Write-Host ""
Write-Host "3️⃣ Testing ReportingFunction (Complete Workflow)..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:7071/api/ReportingFunction" -Method GET -TimeoutSec 30
    Write-Host "✅ Response: $response" -ForegroundColor Green
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check Functions host logs for details" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🎯 VERIFICATION STEPS:" -ForegroundColor Green
Write-Host "=====================" -ForegroundColor Green
Write-Host "1. Open Azure Storage Explorer" -ForegroundColor White
Write-Host "2. Connect to Local Emulator (Default Ports HTTP)" -ForegroundColor White  
Write-Host "3. Navigate to: (Emulator - Default Ports) > Blob Containers > report-data" -ForegroundColor White
Write-Host "4. You should see 'report.xlsx' file!" -ForegroundColor White
Write-Host "5. Navigate to: (Emulator - Default Ports) > Queues > processing-queue" -ForegroundColor White
Write-Host "6. You should see queue messages!" -ForegroundColor White

Write-Host ""
Write-Host "📱 If you don't see the containers/queue:" -ForegroundColor Yellow
Write-Host "- Right-click 'Blob Containers' > Create Blob Container > Name: report-data" -ForegroundColor White
Write-Host "- Right-click 'Queues' > Create Queue > Name: processing-queue" -ForegroundColor White
Write-Host "- Then re-run the AggregationFunction test" -ForegroundColor White
```

## Alternative: Manual Storage Explorer Setup
```powershell
# If you need to create resources manually in Storage Explorer:
Write-Host "📋 Manual Setup in Azure Storage Explorer:" -ForegroundColor Cyan
Write-Host "1. Right-click 'Blob Containers' → 'Create Blob Container'" -ForegroundColor White
Write-Host "   - Name: report-data" -ForegroundColor White
Write-Host "   - Access Level: Private" -ForegroundColor White
Write-Host ""
Write-Host "2. Right-click 'Queues' → 'Create Queue'" -ForegroundColor White  
Write-Host "   - Name: processing-queue" -ForegroundColor White
Write-Host ""
Write-Host "3. Re-run the function tests to populate data" -ForegroundColor White
```

## Verification Commands
```powershell
# Check if storage emulator is accessible
try {
    $blob = Invoke-WebRequest -Uri "http://127.0.0.1:10000/" -Method GET -TimeoutSec 5
    Write-Host "✅ Blob service accessible" -ForegroundColor Green
} catch {
    Write-Host "❌ Blob service not accessible" -ForegroundColor Red
}

try {
    $queue = Invoke-WebRequest -Uri "http://127.0.0.1:10001/" -Method GET -TimeoutSec 5  
    Write-Host "✅ Queue service accessible" -ForegroundColor Green
} catch {
    Write-Host "❌ Queue service not accessible" -ForegroundColor Red
}

# Check if sample Excel file exists
if (Test-Path "sample_report.xlsx") {
    Write-Host "✅ sample_report.xlsx found" -ForegroundColor Green
} else {
    Write-Host "⚠️ sample_report.xlsx not found - functions will fail" -ForegroundColor Yellow
}
```

## Success Indicators
- ✅ Functions start without errors
- ✅ AggregationFunction uploads file successfully  
- ✅ You see report.xlsx in Azure Storage Explorer under report-data container
- ✅ You see messages in processing-queue
- ✅ PresentationFunction can download and process the file
- ✅ ReportingFunction completes the workflow

## Expected Results
After running the AggregationFunction, you should see in **Azure Storage Explorer**:
```
📁 (Emulator - Default Ports) (Key)
├── 📁 Blob Containers
│   └── 📁 report-data
│       └── 📄 report.xlsx ← Your uploaded file!
├── 📁 Queues
│   └── 📁 processing-queue
│       └── 💬 "report-ready" ← Queue message!
```

🎉 **Now you'll be able to see the files and queue messages in Azure Storage Explorer!**

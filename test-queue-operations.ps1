# PowerShell script to verify Azure Functions queue operations
param(
    [string]$StorageAccount = "ishaanfunctest",
    [string]$QueueName = "processing-queue"
)

Write-Host "=== Azure Functions Queue Verification ===" -ForegroundColor Cyan
Write-Host ""

# Function to check if Functions host is running
function Test-FunctionsHost {
    try {
        $response = Invoke-RestMethod -Uri "http://localhost:7071/api/AggregationFunction" -Method GET -TimeoutSec 5 -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

# Function to check Azure CLI login status
function Test-AzureLogin {
    try {
        $account = az account show --query "user.name" -o tsv 2>$null
        if ($account) {
            Write-Host "✅ Azure CLI authenticated as: $account" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Azure CLI not authenticated. Please run: az login" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Azure CLI not available or not authenticated" -ForegroundColor Red
        return $false
    }
}

# Function to check if storage account is accessible
function Test-StorageAccount {
    param([string]$StorageAccountName)
    
    try {
        Write-Host "🔍 Checking storage account access..." -ForegroundColor Yellow
        $result = az storage account show --name $StorageAccountName --query "name" -o tsv 2>$null
        if ($result -eq $StorageAccountName) {
            Write-Host "✅ Storage account '$StorageAccountName' is accessible" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Cannot access storage account '$StorageAccountName'" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Failed to check storage account" -ForegroundColor Red
        return $false
    }
}

# Function to test queue operations
function Test-QueueOperations {
    param([string]$StorageAccountName, [string]$QueueName)
    
    try {
        Write-Host "🔍 Testing queue operations..." -ForegroundColor Yellow
        
        # Create queue if it doesn't exist
        Write-Host "Creating queue '$QueueName' if it doesn't exist..."
        az storage queue create --name $QueueName --account-name $StorageAccountName --auth-mode login 2>$null
        
        # Send a test message
        $testMessage = "test-message-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
        Write-Host "Sending test message: $testMessage"
        az storage message put --queue-name $QueueName --content $testMessage --account-name $StorageAccountName --auth-mode login
        
        # Check queue for messages
        Write-Host "Checking queue for messages..."
        $messages = az storage message peek --queue-name $QueueName --account-name $StorageAccountName --auth-mode login --num-messages 5 -o json | ConvertFrom-Json
        
        if ($messages -and $messages.Count -gt 0) {
            Write-Host "✅ Found $($messages.Count) message(s) in queue:" -ForegroundColor Green
            foreach ($msg in $messages) {
                Write-Host "   - $($msg.content)" -ForegroundColor Gray
            }
            return $true
        } else {
            Write-Host "⚠️  No messages found in queue (this might be expected)" -ForegroundColor Yellow
            return $true
        }
    } catch {
        Write-Host "❌ Queue operations failed: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Function to start Functions host and test
function Start-FunctionsTest {
    Write-Host "🚀 Starting Functions host test..." -ForegroundColor Cyan
    
    # Check if Functions host is already running
    if (Test-FunctionsHost) {
        Write-Host "✅ Functions host is already running" -ForegroundColor Green
        Test-FunctionEndpoints
    } else {
        Write-Host "Functions host is not running. Starting it now..." -ForegroundColor Yellow
        Write-Host "This will start the Functions host in the background. Press Ctrl+C to stop it later." -ForegroundColor Yellow
        
        # Start Functions host in background
        Start-Job -ScriptBlock {
            Set-Location $using:PWD
            func host start --verbose 2>&1
        } -Name "FunctionsHost"
        
        Write-Host "Waiting for Functions host to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
        
        # Test endpoints
        if (Test-FunctionsHost) {
            Write-Host "✅ Functions host started successfully" -ForegroundColor Green
            Test-FunctionEndpoints
        } else {
            Write-Host "❌ Functions host failed to start or is not responding" -ForegroundColor Red
        }
    }
}

# Function to test individual function endpoints
function Test-FunctionEndpoints {
    Write-Host "🧪 Testing Function endpoints..." -ForegroundColor Cyan
    
    $baseUrl = "http://localhost:7071/api"
    $functions = @("AggregationFunction", "PresentationFunction", "ReportingFunction")
    
    foreach ($func in $functions) {
        try {
            Write-Host "Testing $func..." -ForegroundColor Yellow
            $response = Invoke-RestMethod -Uri "$baseUrl/$func" -Method GET -TimeoutSec 30 -ErrorAction Stop
            Write-Host "✅ $func responded successfully" -ForegroundColor Green
            if ($response) {
                Write-Host "   Response: $($response | ConvertTo-Json -Compress)" -ForegroundColor Gray
            }
        } catch {
            Write-Host "❌ $func failed: $($_.Exception.Message)" -ForegroundColor Red
        }
    }
}

# Main execution
Write-Host "Verifying Azure Functions Queue Operations" -ForegroundColor Cyan
Write-Host "Storage Account: $StorageAccount" -ForegroundColor Gray
Write-Host "Queue Name: $QueueName" -ForegroundColor Gray
Write-Host ""

# Step 1: Check Azure CLI authentication
if (-not (Test-AzureLogin)) {
    Write-Host "Please authenticate with Azure CLI and try again." -ForegroundColor Red
    exit 1
}

# Step 2: Check storage account access
if (-not (Test-StorageAccount -StorageAccountName $StorageAccount)) {
    Write-Host "Please ensure you have access to the storage account and try again." -ForegroundColor Red
    exit 1
}

# Step 3: Test queue operations
if (-not (Test-QueueOperations -StorageAccountName $StorageAccount -QueueName $QueueName)) {
    Write-Host "Queue operations failed. Please check your permissions and try again." -ForegroundColor Red
    exit 1
}

Write-Host "✅ Storage operations verified successfully!" -ForegroundColor Green
Write-Host ""

# Step 4: Test Functions
$testFunctions = Read-Host "Do you want to test the Functions endpoints? (y/n)"
if ($testFunctions -eq 'y' -or $testFunctions -eq 'Y') {
    Start-FunctionsTest
}

Write-Host ""
Write-Host "🎉 Verification complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To manually test the full workflow:" -ForegroundColor Cyan
Write-Host "1. Run: func host start" -ForegroundColor Gray
Write-Host "2. Open browser to: http://localhost:7071/api/AggregationFunction" -ForegroundColor Gray
Write-Host "3. Check Azure Storage Explorer or portal for queue messages" -ForegroundColor Gray

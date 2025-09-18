#!/usr/bin/env python3
"""
Local verification script for Azure Functions queue workflow
This script tests the Functions locally and provides guidance for Azure verification
"""

import requests
import time
import json
import subprocess
import sys

def check_functions_host():
    """Check if Functions host is running"""
    try:
        response = requests.get("http://localhost:7071/api/AggregationFunction", timeout=5)
        return True
    except:
        return False

def start_functions_host():
    """Provide instructions to start Functions host"""
    print("🔧 Functions host is not running.")
    print("To start the Functions host, run this command in a separate terminal:")
    print("   func host start")
    print()
    input("Press Enter once the Functions host is running...")

def test_aggregation_function():
    """Test the AggregationFunction endpoint"""
    print("🧪 Testing AggregationFunction...")
    try:
        response = requests.get("http://localhost:7071/api/AggregationFunction", timeout=60)
        if response.status_code == 200:
            print(f"✅ AggregationFunction succeeded: {response.text}")
            return True
        else:
            print(f"❌ AggregationFunction failed: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.Timeout:
        print("⏰ AggregationFunction timed out (this might indicate authentication issues)")
        return False
    except Exception as e:
        print(f"❌ AggregationFunction error: {e}")
        return False

def test_presentation_function():
    """Test the PresentationFunction endpoint"""
    print("🧪 Testing PresentationFunction...")
    try:
        response = requests.get("http://localhost:7071/api/PresentationFunction", timeout=60)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PresentationFunction succeeded: {json.dumps(data, indent=2)}")
            return True, data
        else:
            print(f"❌ PresentationFunction failed: {response.status_code} - {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ PresentationFunction error: {e}")
        return False, None

def test_reporting_function():
    """Test the ReportingFunction endpoint"""
    print("🧪 Testing ReportingFunction...")
    try:
        response = requests.get("http://localhost:7071/api/ReportingFunction", timeout=60)
        if response.status_code == 200:
            print(f"✅ ReportingFunction succeeded: {response.text}")
            return True
        else:
            print(f"❌ ReportingFunction failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ ReportingFunction error: {e}")
        return False

def show_azure_verification_commands():
    """Show commands to verify in Azure"""
    print("\n" + "="*60)
    print("🔍 AZURE VERIFICATION COMMANDS")
    print("="*60)
    print("\nTo verify the queue operations in Azure, run these commands:")
    print()
    
    print("1. Check if queue exists:")
    print("   az storage queue list --account-name ishaanfunctest --auth-mode login")
    print()
    
    print("2. Check messages in the queue:")
    print("   az storage message peek --queue-name processing-queue --account-name ishaanfunctest --auth-mode login --num-messages 10")
    print()
    
    print("3. Check container contents:")
    print("   az storage blob list --container-name report-data --account-name ishaanfunctest --auth-mode login")
    print()
    
    print("4. Monitor queue messages in real-time (run this before testing functions):")
    print("   while ($true) { az storage message peek --queue-name processing-queue --account-name ishaanfunctest --auth-mode login --num-messages 5; Start-Sleep 5 }")
    print()
    
    print("🌐 ALTERNATIVE: Use Azure Storage Explorer")
    print("1. Open Azure Storage Explorer")
    print("2. Sign in with your Azure account")
    print("3. Navigate to: Subscriptions > [Your Subscription] > Storage Accounts > ishaanfunctest")
    print("4. Expand 'Queues' to see the 'processing-queue'")
    print("5. Click on the queue to see messages")

def run_comprehensive_test():
    """Run the complete test workflow"""
    print("🚀 AZURE FUNCTIONS LOCAL VERIFICATION")
    print("="*50)
    
    # Check if Functions host is running
    if not check_functions_host():
        start_functions_host()
    
    if not check_functions_host():
        print("❌ Functions host is still not accessible. Please ensure it's running.")
        return
    
    print("✅ Functions host is running")
    print()
    
    # Test workflow
    print("🔄 Testing complete workflow...")
    print("-" * 30)
    
    # Step 1: Test AggregationFunction (uploads file, sends queue message)
    aggregation_success = test_aggregation_function()
    time.sleep(2)
    
    # Step 2: Test PresentationFunction (downloads file, processes data)
    presentation_success, presentation_data = test_presentation_function()
    time.sleep(2)
    
    # Step 3: Test ReportingFunction (calls PresentationFunction, generates report)
    reporting_success = test_reporting_function()
    
    # Summary
    print("\n" + "="*50)
    print("📊 TEST RESULTS SUMMARY")
    print("="*50)
    
    results = {
        "AggregationFunction": "✅ PASSED" if aggregation_success else "❌ FAILED",
        "PresentationFunction": "✅ PASSED" if presentation_success else "❌ FAILED", 
        "ReportingFunction": "✅ PASSED" if reporting_success else "❌ FAILED"
    }
    
    for func, result in results.items():
        print(f"{func:20} {result}")
    
    if presentation_data:
        print(f"\n📈 Sample Data Processed:")
        for key, value in presentation_data.items():
            print(f"   {key}: {value:.2f}" if isinstance(value, float) else f"   {key}: {value}")
    
    success_count = sum([aggregation_success, presentation_success, reporting_success])
    print(f"\n🎯 Success Rate: {success_count}/3 functions working")
    
    if success_count == 3:
        print("🎉 All functions are working correctly!")
    elif success_count >= 2:
        print("⚠️  Most functions are working, some may have authentication issues with Azure Storage")
    else:
        print("❌ Multiple functions failed. Check Azure CLI authentication and storage permissions")
    
    # Show Azure verification commands
    show_azure_verification_commands()

if __name__ == "__main__":
    run_comprehensive_test()

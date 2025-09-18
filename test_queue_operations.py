#!/usr/bin/env python3
"""
Test script to verify Azure Queue operations and function workflow
"""

import os
import sys
import json
import requests
import time
from azure.storage.queue import QueueClient
from azure.storage.blob import BlobServiceClient
from azure.identity import AzureCliCredential
from azure.core.exceptions import ResourceExistsError

# Configuration
STORAGE_ACCOUNT_NAME = "ishaanfunctest"
QUEUE_NAME = "processing-queue"
CONTAINER_NAME = "report-data"

def get_credential():
    """Get Azure CLI credential for local testing."""
    try:
        return AzureCliCredential()
    except Exception as e:
        print(f"Failed to get Azure CLI credential: {e}")
        return None

def test_queue_operations():
    """Test creating queue and sending messages."""
    print("=== Testing Queue Operations ===")
    
    credential = get_credential()
    if not credential:
        print("❌ Could not authenticate with Azure CLI")
        return False
    
    try:
        # Test queue operations
        queue_url = f"https://{STORAGE_ACCOUNT_NAME}.queue.core.windows.net"
        queue_client = QueueClient(account_url=queue_url, queue_name=QUEUE_NAME, credential=credential)
        
        # Create queue if it doesn't exist
        try:
            queue_client.create_queue()
            print(f"✅ Created queue: {QUEUE_NAME}")
        except ResourceExistsError:
            print(f"✅ Queue already exists: {QUEUE_NAME}")
        
        # Send a test message
        test_message = "test-message-from-script"
        queue_client.send_message(test_message)
        print(f"✅ Sent message to queue: {test_message}")
        
        # Receive messages to verify
        messages = queue_client.receive_messages(max_messages=5)
        message_count = 0
        for message in messages:
            print(f"✅ Received message: {message.content}")
            queue_client.delete_message(message)
            message_count += 1
        
        print(f"✅ Queue operations successful! Processed {message_count} messages")
        return True
        
    except Exception as e:
        print(f"❌ Queue operations failed: {e}")
        return False

def test_blob_operations():
    """Test blob storage operations."""
    print("\n=== Testing Blob Operations ===")
    
    credential = get_credential()
    if not credential:
        print("❌ Could not authenticate with Azure CLI")
        return False
    
    try:
        # Test blob operations
        storage_url = f"https://{STORAGE_ACCOUNT_NAME}.blob.core.windows.net"
        blob_service = BlobServiceClient(account_url=storage_url, credential=credential)
        
        # Create container if it doesn't exist
        try:
            container_client = blob_service.create_container(CONTAINER_NAME)
            print(f"✅ Created container: {CONTAINER_NAME}")
        except ResourceExistsError:
            print(f"✅ Container already exists: {CONTAINER_NAME}")
        
        # Test file upload
        test_file = "sample_report.xlsx"
        if os.path.exists(test_file):
            blob_client = blob_service.get_blob_client(container=CONTAINER_NAME, blob="test-report.xlsx")
            with open(test_file, "rb") as data:
                blob_client.upload_blob(data, overwrite=True)
            print(f"✅ Uploaded test file to blob storage")
            
            # Test download
            download_data = blob_client.download_blob().readall()
            print(f"✅ Downloaded blob: {len(download_data)} bytes")
            return True
        else:
            print(f"⚠️  Test file {test_file} not found, skipping upload test")
            return True
            
    except Exception as e:
        print(f"❌ Blob operations failed: {e}")
        return False

def test_functions_endpoints():
    """Test the Functions HTTP endpoints."""
    print("\n=== Testing Functions Endpoints ===")
    
    functions_base_url = "http://localhost:7071/api"
    
    # Test AggregationFunction
    try:
        print("Testing AggregationFunction...")
        response = requests.get(f"{functions_base_url}/AggregationFunction", timeout=30)
        if response.status_code == 200:
            print(f"✅ AggregationFunction: {response.text}")
        else:
            print(f"❌ AggregationFunction failed: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ AggregationFunction request failed: {e}")
    
    # Test PresentationFunction
    try:
        print("Testing PresentationFunction...")
        response = requests.get(f"{functions_base_url}/PresentationFunction", timeout=30)
        if response.status_code == 200:
            print(f"✅ PresentationFunction: {response.json()}")
        else:
            print(f"❌ PresentationFunction failed: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ PresentationFunction request failed: {e}")
    
    # Test ReportingFunction
    try:
        print("Testing ReportingFunction...")
        response = requests.get(f"{functions_base_url}/ReportingFunction", timeout=30)
        if response.status_code == 200:
            print(f"✅ ReportingFunction: {response.text}")
        else:
            print(f"❌ ReportingFunction failed: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ ReportingFunction request failed: {e}")

def main():
    """Run all tests."""
    print("🚀 Starting Azure Functions Workflow Verification")
    print("=" * 50)
    
    # Test Azure Storage operations first
    queue_success = test_queue_operations()
    blob_success = test_blob_operations()
    
    if not (queue_success and blob_success):
        print("\n❌ Storage operations failed. Please ensure:")
        print("1. Azure CLI is logged in: az login")
        print("2. You have access to the storage account")
        print("3. Storage account exists and managed identity is configured")
        return
    
    # Test Functions if storage works
    print(f"\n✅ Storage operations successful!")
    print("Now testing Functions endpoints (make sure func host start is running)...")
    
    # Give user a moment to start Functions host if needed
    input("Press Enter when Functions host is running (func host start)...")
    
    test_functions_endpoints()
    
    print("\n🎉 Verification complete!")

if __name__ == "__main__":
    main()

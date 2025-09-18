import logging
import os
from azure.storage.blob import BlobServiceClient
from azure.storage.queue import QueueClient
from azure.identity import DefaultAzureCredential, AzureCliCredential
import azure.functions as func

# Azure Storage resources
CONTAINER_NAME = "report-data"
QUEUE_NAME = "processing-queue"
STORAGE_ACCOUNT_NAME = "ishaanfunctest"  # Your storage account name

def get_storage_client():
    """Get appropriate storage client based on environment."""
    # Check if we're using local storage emulator
    connection_string = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
    
    if connection_string and "devstoreaccount1" in connection_string:
        # Using local storage emulator with API version compatibility
        logging.info("Using local storage emulator")
        return {
            "blob_service": BlobServiceClient.from_connection_string(connection_string, api_version='2019-12-12'),
            "queue_service": None,  # Will create queue client separately
            "connection_string": connection_string
        }
    else:
        # Using Azure Storage with managed identity
        logging.info("Using Azure Storage with managed identity")
        credential = get_credential()
        storage_url = f"https://{STORAGE_ACCOUNT_NAME}.blob.core.windows.net"
        queue_url = f"https://{STORAGE_ACCOUNT_NAME}.queue.core.windows.net"
        return {
            "blob_service": BlobServiceClient(account_url=storage_url, credential=credential),
            "queue_service": queue_url,
            "credential": credential
        }

def get_credential():
    """Get appropriate credential based on environment."""
    # For local development, use AzureCliCredential to avoid IMDS endpoint issues
    if os.environ.get("AZURE_FUNCTIONS_ENVIRONMENT") != "Production":
        try:
            return AzureCliCredential()
        except Exception:
            # Fallback to DefaultAzureCredential if CLI credential fails
            return DefaultAzureCredential(exclude_managed_identity_credential=True)
    else:
        # In production (Azure), use DefaultAzureCredential which includes managed identity
        return DefaultAzureCredential()

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("AggregationFunction: received a request.")
    
    # Local Excel file to upload (ensure this file exists in your project directory for testing)
    local_file_path = "sample_report.xlsx"
    if not os.path.exists(local_file_path):
        return func.HttpResponse(f"File {local_file_path} not found.", status_code=500)
    
    try:
        # Get storage client (local emulator or Azure)
        storage_config = get_storage_client()
        blob_service = storage_config["blob_service"]
        
        # 1. Upload Excel to Blob storage
        blob_client = blob_service.get_blob_client(container=CONTAINER_NAME, blob="report.xlsx")
        
        # Create container if it doesn't exist (for local emulator)
        try:
            container_client = blob_service.get_container_client(CONTAINER_NAME)
            container_client.create_container()
            logging.info(f"Created container '{CONTAINER_NAME}'")
        except Exception as e:
            logging.info(f"Container '{CONTAINER_NAME}' already exists or creation failed: {e}")
        
        # Upload the file
        with open(local_file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=True)
        logging.info(f"✅ Uploaded {local_file_path} to blob container '{CONTAINER_NAME}' as 'report.xlsx'.")
        
        # 2. Send message to queue
        if storage_config.get("connection_string"):
            # Local emulator with API version compatibility
            queue_client = QueueClient.from_connection_string(
                storage_config["connection_string"], 
                QUEUE_NAME,
                api_version='2019-12-12'
            )
            # Create queue if it doesn't exist
            try:
                queue_client.create_queue()
                logging.info(f"Created queue '{QUEUE_NAME}'")
            except Exception as e:
                logging.info(f"Queue '{QUEUE_NAME}' already exists or creation failed: {e}")
        else:
            # Azure Storage with managed identity
            queue_client = QueueClient(
                account_url=storage_config["queue_service"], 
                queue_name=QUEUE_NAME, 
                credential=storage_config["credential"]
            )
        
        # Send queue message
        queue_client.send_message("report-ready")
        logging.info(f"✅ Sent 'report-ready' message to queue '{QUEUE_NAME}'.")
        
        return func.HttpResponse(
            f"✅ Success! File uploaded to blob storage and message sent to queue. "
            f"Check Azure Storage Explorer for the file in '{CONTAINER_NAME}' container.",
            status_code=200
        )
    
    except Exception as e:
        logging.error(f"AggregationFunction error: {e}")
        return func.HttpResponse(f"Error: {e}", status_code=500)
        
        return func.HttpResponse("Aggregation done: data uploaded and message queued.", status_code=200)
    except Exception as e:
        logging.error(f"AggregationFunction error: {e}")
        return func.HttpResponse(f"Error: {e}", status_code=500)

import logging
import os
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential, AzureCliCredential
import pandas as pd
import azure.functions as func

CONTAINER_NAME = "report-data"
STORAGE_ACCOUNT_NAME = "ishaanfunctest"  # Your storage account name

def get_storage_client():
    """Get appropriate storage client based on environment."""
    # Check if we're using local storage emulator
    connection_string = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
    
    if connection_string and "devstoreaccount1" in connection_string:
        # Using local storage emulator
        logging.info("Using local storage emulator")
        return BlobServiceClient.from_connection_string(connection_string)
    else:
        # Using Azure Storage with managed identity
        logging.info("Using Azure Storage with managed identity")
        credential = get_credential()
        storage_url = f"https://{STORAGE_ACCOUNT_NAME}.blob.core.windows.net"
        return BlobServiceClient(account_url=storage_url, credential=credential)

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
    logging.info("PresentationFunction: fetch data request received.")
    try:
        # Get storage client (local emulator or Azure)
        blob_service = get_storage_client()
        
        # Download the Excel blob from storage
        blob_client = blob_service.get_blob_client(container=CONTAINER_NAME, blob="report.xlsx")
        blob_data = blob_client.download_blob().readall()
        logging.info(f"✅ Downloaded 'report.xlsx' from container '{CONTAINER_NAME}'.")
        
        # Process the Excel data (using pandas for demonstration)
        df = pd.read_excel(blob_data)
        logging.info(f"DataFrame loaded: {df.shape[0]} rows, {df.shape[1]} columns.")
        summary = {}
        if not df.empty:
            # Example: compute mean of numeric columns
            for col in df.select_dtypes(include='number').columns:
                summary[col] = float(df[col].mean())
        logging.info(f"✅ Computed summary stats: {summary}")
        
        # Return summary as JSON string
        return func.HttpResponse(func.HttpResponse.from_json(summary), mimetype="application/json", status_code=200)
    except Exception as e:
        logging.error(f"PresentationFunction error: {e}")
        return func.HttpResponse(f"Error fetching data: {e}", status_code=500)
        return func.HttpResponse(f"Error fetching data: {e}", status_code=500)

import logging
import os
import requests
import azure.functions as func

# URL of the PresentationFunction (adjust hostname for Azure deployment)
PRESENTATION_URL = os.environ.get("PRESENTATION_URL", "http://localhost:7071/api/PresentationFunction")

def main(req: func.HttpRequest) -> func.HttpResponse:
    # For local testing, we're using HTTP trigger instead of queue trigger
    logging.info("ReportingFunction triggered by HTTP request (local development).")
    try:
        # Call PresentationFunction to get processed data
        logging.info("Calling PresentationFunction for data...")
        resp = requests.get(PRESENTATION_URL)
        if resp.status_code != 200:
            logging.error(f"PresentationFunction HTTP {resp.status_code}: {resp.text}")
            return func.HttpResponse(f"Error calling PresentationFunction: {resp.status_code}", status_code=500)
        data = resp.json()
        logging.info(f"Data received from PresentationFunction: {data}")
        
        # Simulate PPT creation with the data
        logging.info("Simulating PPT generation using received data...")
        slides = []
        for i, (metric, value) in enumerate(data.items(), start=1):
            slide_info = f"Slide {i}: {metric} = {value}"
            slides.append(slide_info)
            logging.info(slide_info)
        logging.info("PPT generation simulation complete.")
        
        return func.HttpResponse(f"Report generated successfully. Slides: {'; '.join(slides)}", status_code=200)
    except Exception as e:
        logging.error(f"ReportingFunction error: {e}")
        return func.HttpResponse(f"Error: {e}", status_code=500)

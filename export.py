import csv
import json
import logging
import os
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

def save_to_csv(data: List[Dict[str, Any]], filename: str = "output.csv") -> None:
    """
    Saves a list of dictionaries to a CSV file with robust error handling.
    """
    if not data:
        logger.warning("No data to save to CSV.")
        return

    try:
        keys = data[0].keys()
        # Ensure directories exist
        os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
        
        with open(filename, 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys)
            dict_writer.writeheader()
            dict_writer.writerows(data)
        logger.info(f"Data successfully saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save CSV to {filename}: {e}")

def save_to_json(data: List[Dict[str, Any]], filename: str = "output.json") -> None:
    """
    Saves a list of dictionaries to a JSON file with robust error handling.
    """
    if not data:
        logger.warning("No data to save to JSON.")
        return

    try:
        os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as output_file:
            json.dump(data, output_file, indent=4)
        logger.info(f"Data successfully saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save JSON to {filename}: {e}")

if __name__ == "__main__":
    # Example data for testing
    sample_data = [
        {"name": "Startup Alpha", "website": "https://alpha.com", "email": "contact@alpha.com"},
        {"name": "Beta Inc", "website": "https://beta.io", "email": "hello@beta.io"}
    ]
    save_to_csv(sample_data, "sample-output.csv")
    save_to_json(sample_data, "sample-output.json")

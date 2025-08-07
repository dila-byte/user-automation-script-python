 
import csv
import requests
from typing import Dict, List, Optional

API_ENDPOINT = "http://127.0.0.1/api/create_user"
REQUIRED_FIELDS = ['name', 'email', 'role']
ERROR_LOG_FILE = "error_log.txt"
REQUEST_TIMEOUT = 10

def log_error(error_message: str) -> None:
    with open(ERROR_LOG_FILE, 'a') as error_file:
        error_file.write(f"{error_message}\n")

def validate_user_data(user_data: Dict) -> Optional[str]:
    for field in REQUIRED_FIELDS:
        if not user_data.get(field):
            return f"Missing required field: {field}"
    return None

def create_user(user_data: Dict) -> bool:
    try:
        response = requests.post(
            API_ENDPOINT,
            json=user_data,
            timeout=REQUEST_TIMEOUT
        )
        
        if response.status_code in (200, 201):
            return True
        
        error_msg = (f"API request failed for user {user_data.get('email')}. "
                    f"Status code: {response.status_code}. Response: {response.text}")
        log_error(error_msg)
        return False
        
    except requests.exceptions.RequestException as e:
        error_msg = f"Request failed for user {user_data.get('email')}: {str(e)}"
        log_error(error_msg)
        return False

def process_csv(file_path: str) -> Dict[str, List]:
    stats = {
        'total_rows': 0,
        'successful_creations': 0,
        'skipped_rows': 0,
        'failed_creations': 0
    }

    with open(file_path, 'r') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            stats['total_rows'] += 1
            
            validation_error = validate_user_data(row)
            if validation_error:
                log_error(f"Skipped row {stats['total_rows']}: {validation_error}. Data: {row}")
                stats['skipped_rows'] += 1
                continue
            
            if create_user(row):
                stats['successful_creations'] += 1
            else:
                stats['failed_creations'] += 1
    
    return stats

def main():
    try:
        print("Starting user creation process...")
        stats = process_csv("users.csv")
        
        print("\nProcess completed with the following results:")
        print(f"Total rows processed: {stats['total_rows']}")
        print(f"Successful user creations: {stats['successful_creations']}")
        print(f"Skipped rows (missing data): {stats['skipped_rows']}")
        print(f"Failed user creations: {stats['failed_creations']}")
        
    except FileNotFoundError:
        error_msg = "Error: CSV file not found."
        print(error_msg)
        log_error(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg)
        log_error(error_msg)

if __name__ == "__main__":
    main()
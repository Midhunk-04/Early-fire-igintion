import requests
import json
import time
import os

BASE_URL = "http://127.0.0.1:5001"
LAT, LON = 29.79, 80.84

def run_e2e_test():
    session = requests.Session()
    
    print(f"1. Attempting login as 'admin'...")
    login_data = {"username": "admin", "password": "admin123"}
    resp = session.post(f"{BASE_URL}/login", data=login_data)
    
    if "dashboard" in resp.url or resp.status_code == 200:
        print("   LOGIN SUCCESSFUL.")
    else:
        print(f"   LOGIN FAILED. Status: {resp.status_code}")
        return

    print(f"2. Submitting coordinate fetch for Lat:{LAT}, Lon:{LON}...")
    fetch_data = {"latitude": LAT, "longitude": LON}
    resp = session.post(f"{BASE_URL}/fetch", data=fetch_data, allow_redirects=True)
    
    if resp.status_code == 200:
        print("   FETCH REQUEST SUBMITTED & PROCESSED.")
        print(f"   Final URL: {resp.url}")
        
        # Check for results in the response text
        if "High" in resp.text or "Moderate" in resp.text or "Critical" in resp.text or "Low" in resp.text:
            print("   SCIENTIFIC RESULT DETECTED IN HTML.")
        else:
            print("   WARNING: Could not find risk level in results page.")
    else:
        print(f"   FETCH FAILED. Status: {resp.status_code}")
        return

    print(f"3. Verifying Proof Data in backend/fetched_data...")
    files = [f for f in os.listdir('backend/fetched_data') if f.endswith('.json')]
    if files:
        latest = sorted(files)[-1]
        print(f"   SUCCESS: Found proof file: {latest}")
        with open(os.path.join('backend', 'fetched_data', latest), 'r') as f:
            data = json.load(f)
            print(f"   DATA PREVIEW: LST count={len(data.get('LST', []))}, NDVI count={len(data.get('NDVI', []))}")
    else:
        print("   FAILED: No proof JSON found.")

if __name__ == "__main__":
    run_e2e_test()

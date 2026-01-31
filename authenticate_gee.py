import ee

print("============================================================")
print("Earth Engine Authentication Helper")
print("============================================================")
print("This script will help you authenticate without needing gcloud.")
print("1. A browser window will open (or a link will appear).")
print("2. Log in with your Google account.")
print("3. Copy the authorization code and paste it here.")
print("============================================================")

try:
    # Using 'notebook' mode often avoids the gcloud dependency
    ee.Authenticate(auth_mode='notebook')
    print("\nAuthentication successful! Initializing...")
    ee.Initialize()
    print("Google Earth Engine is ready.")
except Exception as e:
    print(f"\nAuthentication Failed: {e}")
    print("\nTry running: earthengine authenticate --auth_mode=notebook")

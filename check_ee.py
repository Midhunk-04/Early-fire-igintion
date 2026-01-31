import ee
try:
    ee.Initialize()
    print("EE_INITIALIZED")
except Exception as e:
    print(f"EE_FAILED: {e}")

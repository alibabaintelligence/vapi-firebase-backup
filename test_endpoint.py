# test_endpoint.py
import requests
import json

# --- CONFIGURATION ---
# ‼️ IMPORTANT: REPLACE THIS WITH YOUR ACTUAL FLY.IO APP URL ‼️
FLY_APP_URL = "https://vapi-firebase-server.fly.dev" 
# ---------------------

ENDPOINT = "/create-order"
full_url = f"{FLY_APP_URL}{ENDPOINT}"

# This dictionary represents the `parameters` that your Vapi prompt would extract.
# You can change these values to test different scenarios.
test_order_params = {
    "nombre_cliente": "Cliente de Prueba (Python)",
    "telefono": "555-TEST-1234",
    "tipo_de_pedido": "pickup", # Can be "pickup" or "delivery"
    "platillos": "1 empanada de carne picante, 2 empanadas de humita",
    "precio_total": 162, # This should be a number
    "metodo_pago": "efectivo"
}

# This is the full payload structure that Vapi sends.
# Your server expects the order details to be nested inside `tool_call.parameters`.
vapi_payload = {
    "tool_call": {
        "parameters": test_order_params
    }
}

print(f"▶️  Sending POST request to: {full_url}")
print("▶️  Payload being sent:")
print(json.dumps(vapi_payload, indent=2))
print("-" * 30)

try:
    # We send the request with the payload automatically converted to JSON
    # and the correct Content-Type header set.
    response = requests.post(full_url, json=vapi_payload, timeout=20)

    # Check the HTTP status code from the server
    status_code = response.status_code
    print(f"◀️  Server responded with Status Code: {status_code}")

    # Try to parse the JSON response from the server
    try:
        response_data = response.json()
        print("◀️  Response JSON:")
        print(json.dumps(response_data, indent=2))
    except json.JSONDecodeError:
        print("◀️  Response Body (not valid JSON):")
        print(response.text)

    # Final check
    if status_code == 200:
        print("\n✅ SUCCESS: The endpoint seems to be working correctly!")
        print("➡️  NEXT STEP: Check your Firebase Firestore 'orders' collection for a new document.")
    else:
        print(f"\n❌ FAILED: The server returned an error code ({status_code}). Check the server logs on Fly.io for details.")
        print("➡️  To check logs, run: fly logs -a your-unique-app-name")


except requests.exceptions.RequestException as e:
    print(f"\n❌ FAILED: Could not connect to the server.")
    print(f"   Error: {e}")
    print("\n   Troubleshooting steps:")
    print("   1. Is the `FLY_APP_URL` variable correct?")
    print("   2. Is your application successfully deployed and running on Fly.io? (Check with `fly status`)")
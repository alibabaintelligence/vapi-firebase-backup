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
    "id_restaurante": "pizzaHut1",
    "nombre_cliente": "Cliente de Prueba (Python)",
    "telefono": "555-TEST-1234",  # Can be empty string or omitted
    "tipo_de_pedido": "pickup", # Can be "pickup" or "delivery"
    "platillos": "1 empanada de carne picante, 2 empanadas de humita",
    "precio_total": 162, # Can be omitted or 0 - will default to 0
    "metodo_pago": "efectivo",
    "region": "MX"  # Can be omitted - will default to "MX"
}

# Test scenarios you can try:
# 1. Missing phone: set "telefono": "" or remove the line
# 2. Missing price: set "precio_total": 0 or remove the line
# 3. Missing region: remove the "region" line - will default to "MX"
# 4. All missing: remove all optional parameter lines

# Example: Test with missing phone and price
test_order_params_missing = {
    "id_restaurante": "pizzaHut1",
    "nombre_cliente": "Cliente Sin Telefono y Precio",
    # "telefono": "",  # Commented out to test missing phone
    "tipo_de_pedido": "pickup",
    "platillos": "1 empanada de queso",
    # "precio_total": 0,  # Commented out to test missing price
    "metodo_pago": "efectivo",
    # "region": "MX",  # Commented out to test missing region - will default to "MX"
}

# Uncomment the line below to test with missing parameters
# test_order_params = test_order_params_missing

# Test case for pizzaHutEN1 automatic conversion
test_order_params_en = {
    "id_restaurante": "pizzaHutEN1",  # This will automatically become "pizzaHut1" with region "US"
    "nombre_cliente": "Test English Customer",
    "telefono": "555-ENGLISH-123",
    "tipo_de_pedido": "pickup",
    "platillos": "2 pepperoni pizzas, 1 margherita",
    "precio_total": 45,
    "metodo_pago": "credit_card"
    # Note: no region specified - will automatically become "US" due to pizzaHutEN1
}

# Uncomment the line below to test the pizzaHutEN1 automatic conversion
# test_order_params = test_order_params_en

# Test case for lasAlitasCentritoValle order ID conversion
test_order_params_alitas = {
    "id_restaurante": "lasAlitasCentritoValle",  # Order ID will use "papaJohns1" but restaurantId stays "lasAlitasCentritoValle"
    "nombre_cliente": "Alitas Customer",
    "telefono": "555-ALITAS-123",
    "tipo_de_pedido": "delivery",
    "platillos": "12 alitas buffalo, 1 orden de papas",
    "precio_total": 180,
    "metodo_pago": "efectivo",
    "region": "MX"
}

# Uncomment the line below to test the lasAlitasCentritoValle order ID conversion
# test_order_params = test_order_params_alitas

# This is the full payload structure that Vapi sends.
# Your server expects the order details to be nested inside `tool_call.function.arguments`.
vapi_payload = {
    "tool_call": {
        "function": {
            "arguments": test_order_params
        }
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
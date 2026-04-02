import json
import requests
import csv
import os
import base64
from crypto_utils import encrypt_data

DEVICE_ID = "device1"
SERVER_URL = "http://localhost:5000/send"

# 🔐 Shared AES key (32 bytes)
SHARED_KEY = base64.b64decode("xgmTj/zKVhHSOodGXV64R2L1A9oTWyvLsN+c1Dapy7Y=")

DATASET_PATH = os.path.join("data", "telemetry.csv")

# 📄 CSV loader
def load_csv(path):
    dataset = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dataset.append(row)
    return dataset

dataset = load_csv(DATASET_PATH)

# Send each row individually
for i, row in enumerate(dataset, 1):
    plaintext = json.dumps(row).encode()   # Encode single row
    aad = DEVICE_ID.encode()

    # Encrypt
    encrypted_packet = encrypt_data(key=SHARED_KEY, plaintext=plaintext, aad=aad)

    # 🔹 Print only nonce and ciphertext (already base64-encoded)
    print(f"\nRow {i} Nonce: {encrypted_packet['nonce']}")
    print(f"Row {i} Ciphertext: {encrypted_packet['ciphertext']}")

    # Prepare payload for server
    payload = {
        "device_id": DEVICE_ID,
        "payload": encrypted_packet
    }

    # Send to Flask server
    try:
        res = requests.post(SERVER_URL, json=payload)
        print("Server Response:", res.text)
    except requests.exceptions.RequestException as e:
        print("Error sending data:", e)

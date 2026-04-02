from flask import Flask, request
import subprocess
import os
import json
import base64
from crypto_utils import decrypt_data

app = Flask(__name__)

# 🔐 Shared AES key
DEVICE_KEYS = {
    "device1": base64.b64decode("xgmTj/zKVhHSOodGXV64R2L1A9oTWyvLsN+c1Dapy7Y=")
}

# 🌐 Fabric environment
FABRIC_ENV = os.environ.copy()
FABRIC_ENV["PATH"] = "/home/vboxuser/fabric-samples/bin:" + FABRIC_ENV["PATH"]
FABRIC_ENV["FABRIC_CFG_PATH"] = "/home/vboxuser/fabric-samples/config"
FABRIC_ENV["CORE_PEER_TLS_ENABLED"] = "true"
FABRIC_ENV["CORE_PEER_LOCALMSPID"] = "Org1MSP"
FABRIC_ENV["CORE_PEER_TLS_ROOTCERT_FILE"] = "/home/vboxuser/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt"
FABRIC_ENV["CORE_PEER_MSPCONFIGPATH"] = "/home/vboxuser/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp"
FABRIC_ENV["CORE_PEER_ADDRESS"] = "localhost:7051"

PEER_BIN = "/home/vboxuser/fabric-samples/bin/peer"

@app.route('/send', methods=['POST'])
def receive():
    content = request.json
    device_id = content['device_id']
    encrypted_packet = content['payload']

    key = DEVICE_KEYS.get(device_id)
    if not key:
        return "Unknown device", 400

    aad = device_id.encode()

    # 🔓 AES-GCM verify
    try:
        plaintext = decrypt_data(key, encrypted_packet, aad)
        dataset = json.loads(plaintext.decode())
        print("✔ Verified Dataset from", device_id)
    except Exception as e:
        return f"Tampered or Invalid Data: {e}", 400

    # ⛓ Invoke with BOTH ORGS
    cmd = [
        PEER_BIN, "chaincode", "invoke",
        "-o", "localhost:7050",
        "--ordererTLSHostnameOverride", "orderer.example.com",
        "--tls",
        "--cafile",
        "/home/vboxuser/fabric-samples/test-network/organizations/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem",

        "-C", "mychannel",
        "-n", "iotcc",

        # Org1 peer
        "--peerAddresses", "localhost:7051",
        "--tlsRootCertFiles",
        "/home/vboxuser/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt",

        # Org2 peer
        "--peerAddresses", "localhost:9051",
        "--tlsRootCertFiles",
        "/home/vboxuser/fabric-samples/test-network/organizations/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt",

        "--waitForEvent",

        "-c", json.dumps({
            "function": "StoreData",
            "Args": [device_id, json.dumps(dataset)]
        })
    ]

    result = subprocess.run(cmd, env=FABRIC_ENV, capture_output=True, text=True)

    print("==== FABRIC STDOUT ====\n", result.stdout)
    print("==== FABRIC STDERR ====\n", result.stderr)

    if result.returncode != 0:
        return "Blockchain write failed", 500

    return "Secure Data Stored in Blockchain!"

if __name__ == "__main__":
    print("🚀 Flask IoT Server running on port 5000...")
    app.run(host="0.0.0.0", port=5000, debug=True)

#!/bin/bash

# Absolute paths for Fabric binaries and config
export PATH=/home/vboxuser/fabric-samples/bin:$PATH
export FABRIC_CFG_PATH=/home/vboxuser/fabric-samples/config

# Org1 environment variables
export CORE_PEER_TLS_ENABLED=true
export CORE_PEER_LOCALMSPID="Org1MSP"
export CORE_PEER_TLS_ROOTCERT_FILE=/home/vboxuser/fabric-samples/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt
export CORE_PEER_MSPCONFIGPATH=/home/vboxuser/fabric-samples/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp
export CORE_PEER_ADDRESS=localhost:7051

# Sanity check for MSP
if [ ! -d "$CORE_PEER_MSPCONFIGPATH" ]; then
    echo "$(date) ERROR: MSP path not found: $CORE_PEER_MSPCONFIGPATH" >> query.log
    exit 1
fi

# Run the chaincode query and append output to log
peer chaincode query -C mychannel -n iotcc -c '{"Args":["ReadData","device1"]}' >> query.log 2>&1


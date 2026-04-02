package main

import (
	"encoding/json"
	"fmt"

	"github.com/hyperledger/fabric-contract-api-go/contractapi"
)

type SmartContract struct {
	contractapi.Contract
}

type IoTRecord struct {
	DeviceID string `json:"device_id"`
	TxID     string `json:"tx_id"`
	Data     string `json:"data"`
}

////////////////////////////////////////////////////////////
// 🔐 Store verified IoT dataset (unique per transaction)
////////////////////////////////////////////////////////////
func (s *SmartContract) StoreData(ctx contractapi.TransactionContextInterface, deviceID string, dataset string) error {

	txID := ctx.GetStub().GetTxID()

	record := IoTRecord{
		DeviceID: deviceID,
		TxID:     txID,
		Data:     dataset,
	}

	recordBytes, err := json.Marshal(record)
	if err != nil {
		return err
	}

	key, err := ctx.GetStub().CreateCompositeKey("device", []string{deviceID, txID})
	if err != nil {
		return err
	}

	return ctx.GetStub().PutState(key, recordBytes)
}

////////////////////////////////////////////////////////////
// 📖 Read one record
////////////////////////////////////////////////////////////
func (s *SmartContract) ReadData(ctx contractapi.TransactionContextInterface, deviceID string, txID string) (string, error) {

	key, err := ctx.GetStub().CreateCompositeKey("device", []string{deviceID, txID})
	if err != nil {
		return "", err
	}

	bytes, err := ctx.GetStub().GetState(key)
	if err != nil || bytes == nil {
		return "", fmt.Errorf("record not found")
	}

	return string(bytes), nil
}

////////////////////////////////////////////////////////////
// 📚 Query all records of a device
////////////////////////////////////////////////////////////
func (s *SmartContract) QueryByDevice(ctx contractapi.TransactionContextInterface, deviceID string) ([]*IoTRecord, error) {

	resultsIterator, err := ctx.GetStub().GetStateByPartialCompositeKey("device", []string{deviceID})
	if err != nil {
		return nil, err
	}
	defer resultsIterator.Close()

	var records []*IoTRecord

	for resultsIterator.HasNext() {
		response, err := resultsIterator.Next()
		if err != nil {
			return nil, err
		}

		var record IoTRecord
		err = json.Unmarshal(response.Value, &record) // ✅ fixed
		if err != nil {
			return nil, err
		}

		records = append(records, &record)
	}

	return records, nil
}

////////////////////////////////////////////////////////////
// 📦 Get ALL records
////////////////////////////////////////////////////////////
func (s *SmartContract) GetAllRecords(ctx contractapi.TransactionContextInterface) ([]*IoTRecord, error) {

    resultsIterator, err := ctx.GetStub().GetStateByPartialCompositeKey("device", []string{})
    if err != nil {
        return nil, err
    }
    defer resultsIterator.Close()

    var records []*IoTRecord

    for resultsIterator.HasNext() {
        response, err := resultsIterator.Next()
        if err != nil {
            return nil, err
        }

        var record IoTRecord
        err = json.Unmarshal(response.Value, &record)
        if err != nil {
            continue
        }

        records = append(records, &record)
    }

    return records, nil
}

func main() {
	cc, err := contractapi.NewChaincode(new(SmartContract))
	if err != nil {
		panic(err.Error())
	}
	if err := cc.Start(); err != nil {
		panic(err.Error())
	}
}


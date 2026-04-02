'use strict';

const { Contract} = require('fabric-contract-api');

class FarmDataContract extends Contract{
    
    async addFarmData(ctx,recordId, dataHash){
        const exists = await ctx.stub.getState(recordId);
        if(exists && exists.length >0)
        {
            throw new Error(`Record ${record} already exists`);
        }
        
        const record= {
            recordId,
            dataHash,
            timestamp: new Data().toISOString()
        };
        
        await ctx.stub.putState(recordId,Buffer.from(JSON.stringify(record)));
        return JSON.stringify(record);
    }
    
    async getFarmData(ctx.recordId)
    {
        const recordJSON = await ctx.stub.getState(recordId);
        if(!recordJSON || recordJSON.length==0){
            throw new Error(`Record ${recordId} does not exist`);
        }
        return recordJSON.toString();
    }
}

module.exports = FarmDataContract;



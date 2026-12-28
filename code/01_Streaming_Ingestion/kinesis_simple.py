import dlt

kinesis_config = {
    "streamName": "<telematics-stream-name>",
    "region": "<region>",
    "serviceCredential": "<kinesis-service-credential-name>",
    "initialPosition": "earliest"
}

@dlt.table(
    name="telematics_raw",
    comment="Raw Kinesis records, unparsed",
    table_properties={"quality": "bronze"}
)
def bronze_table():
    raw_stream = (
        spark.readStream
        .format("kinesis")
        .options(**kinesis_config)
        .load()
        )
    return raw_stream

# Server Room Environment Monitor on AWS IoT Core

![Architecture diagram](diagram/architecture.png)

A small, secure IoT pipeline that mirrors what a network operations centre does by hand. A sensor reports temperature and humidity, every reading is stored, and an email goes out the moment a value leaves its safe range.

**Author:** Reinmar Von Landicho  
**Status:** Template validated with cfn-lint and deployed to AWS in ap-southeast-2, where stack creation completed. The sensor run and alert email are not yet captured.  

---

## What it does

- A Python sensor publishes JSON readings over MQTT with mutual TLS.
- AWS IoT Core authenticates the device with its own X.509 certificate.
- A storage rule writes every reading to DynamoDB, keyed by sensor and timestamp, with a 30 day TTL.
- An alert rule matches only out of range readings and publishes them to an SNS topic, which emails the subscriber.

## Security choices

- The device policy allows one client ID to connect and one topic to publish to, and nothing else.
- The IoT rules assume a role limited to `dynamodb:PutItem` on one table and `sns:Publish` on one topic.
- The DynamoDB table uses server side encryption.
- No endpoint, certificate or key lives in the code or the repo. The sensor reads its endpoint from an environment variable and its certificates from a `certs/` folder that `.gitignore` blocks.

## Repository layout

| Path | Purpose |
| --- | --- |
| `infra/template.yaml` | CloudFormation for the thing, policy, table, topic, role and both rules |
| `sensor/publish.py` | Simulated sensor |
| `diagram/` | Architecture diagram as PNG and SVG, with the script that draws it |

## Deploy

1. Deploy the stack.

   ```bash
   aws cloudformation deploy --template-file infra/template.yaml \
     --stack-name serverroom-monitor --capabilities CAPABILITY_IAM \
     --parameter-overrides AlertEmail=you@example.com
   ```

2. Confirm the subscription email from AWS, otherwise no alert will arrive.
3. Create the device certificate and attach it, keeping the files in `certs/`.

   ```bash
   mkdir certs
   aws iot create-keys-and-certificate --set-as-active \
     --certificate-pem-outfile certs/device.pem.crt \
     --private-key-outfile certs/private.pem.key \
     --query certificateArn --output text
   aws iot attach-policy --policy-name serverroom-monitor-sensor-policy --target <certificateArn>
   aws iot attach-thing-principal --thing-name serverroom-monitor-sensor-01 --principal <certificateArn>
   ```

4. Download the Amazon Root CA 1 file into `certs/AmazonRootCA1.pem`.
5. Run the sensor.

   ```bash
   pip install -r sensor/requirements.txt
   export IOT_ENDPOINT=$(aws iot describe-endpoint --endpoint-type iot:Data-ATS --query endpointAddress --output text)
   python sensor/publish.py
   ```

The last readings in each run climb past the 28 degree limit, so the alert email should arrive before the run ends.

## Screenshots

Account IDs are masked in every image.

![Stack creation complete](docs/fig01-stack-create-complete.png)

*Figure 1. CloudFormation stack `serverroom-monitor` created in ap-southeast-2.*

![Stack resources](docs/fig02-stack-resources.png)

*Figure 2. The seven resources the stack created.*

![Stack outputs](docs/fig03-stack-outputs.png)

*Figure 3. Stack outputs for the thing, policy, table and topic.*

![IoT rules](docs/fig04-iot-rules.png)

*Figure 4. The storage and alert rules, both active.*

![DynamoDB table](docs/fig05-dynamodb-readings-table.png)

*Figure 5. The readings table, active with `sensorId` as the partition key.*
## Clean up

Delete the stack, then deactivate and delete the device certificate.

## Limits and next steps

- The sensor is simulated. A real build would read a sensor such as a DHT22 on a Raspberry Pi.
- Alerts have no deduplication, so a sustained fault sends one email per reading.
- Next steps are a CloudWatch alarm on rule errors and a dashboard over the stored readings.

---

© 2026 Reinmar Von Landicho. Diagram created with Claude. All rights reserved.

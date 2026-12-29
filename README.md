# Insurance Claims Platform

Insurers want to pay honest claims quickly and look harder at suspicious ones. This Databricks project brings policy, customer, claim, vehicle sensor and accident photo data together, estimates damage from the photos and applies rules that sort claims into "release funds" or "needs investigation".

| | |
|---|---|
| **Problem** | Claim evidence is spread across databases, sensor streams and photos |
| **Built with** | Databricks, PySpark, Delta Live Tables, Auto Loader, Kinesis, SQL Server, MLflow, Hugging Face |
| **Sample data** | 12,991 claims, 12,237 policies, 7,061 customers, vehicle telematics and accident photos |
| **Status** | Learning project, modelled on the Databricks Smart Claims demo |

![Animated overview of the platform](ProjectViz.gif)

## How it works

```mermaid
flowchart LR
    K["Kinesis<br/>vehicle sensors"]:::a --> B["Bronze<br/>raw"]:::d
    Q["SQL Server<br/>policies, claims, customers"]:::a --> B
    I["S3<br/>accident photos"]:::a --> B
    B --> SV["Silver<br/>cleaned and checked"]:::b --> G["Gold<br/>joined"]:::c
    SV --> M["Photo model<br/>damage severity"]:::b --> R["Rule engine"]:::b
    G --> R --> V["Dashboard"]:::c
    classDef a fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef b fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef c fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef d fill:#ffedd5,stroke:#ea580c,color:#7c2d12
```

**1. Bring the data in.** Sensor readings stream from Kinesis, database changes are captured from SQL Server, and new photos are picked up from S3 as they arrive.

**2. Clean it.** The silver layer fixes dates and names and corrects negative premiums. Quality checks track bad records, such as claims without a number or coordinates that cannot exist.

**3. Join it.** The gold layer combines each claim with its policy, its customer and the vehicle's average speed and location.

**4. Read the photos.** A ResNet-50 image model, pre-trained on general images, is fine-tuned to label damage as ok, minor or major. MLflow tracks it and registers the production version.

**5. Decide.** The rule engine compares the evidence and gives each claim an outcome.

## The rule engine

Rules are stored as rows in a Delta table instead of being written into the pipeline. An analyst can add a rule or switch one off without a code release.

| Check | Question it answers |
|---|---|
| Policy date | Was the policy active on the claim date? |
| Claim amount | Is the claim within the insured sum? |
| Severity | Does the photo match the damage that was reported? |
| Speed | Was the vehicle travelling above 45? |
| Release funds | Did the date, amount and severity checks all pass? |

## Design decisions

| Decision | Why |
|---|---|
| Bronze, silver and gold layers | Raw data is kept, so any later step can be fixed and rerun. |
| Track quality problems instead of dropping rows | A claim with a bad field still needs a person to look at it. |
| Fine-tune an existing model | There are only 56 labelled photos, far too few to train from scratch. |
| Refer to the model by a "prod" alias | A new version can go live without changing the scoring code. |

## Limitations

- **The policy date rule is reversed.** It marks a claim valid only when the policy has already expired. In the sample data it passes the 358 claims made after expiry and rejects the 12,633 made while the policy was active. The fix is to check that the claim date falls between the start and expiry dates.
- **The photo model is a demonstration.** It learned from 56 images, and its confusion matrix includes the images it trained on, so it is not a fair accuracy test.
- **Claim photos are reused.** The sample claims share 15 photos.
- **Map locations are random.** `geocode()` returns made-up coordinates to keep demo runs fast.
- **The app is not included.** Only the dashboard has been uploaded.

## Run it

You need a Databricks workspace with Unity Catalog.

1. Create the catalog `smart_claims_dev` with schemas `00_landing`, `01_bronze`, `02_silver` and `03_gold`.
2. Upload the claim photos, metadata and training images from `data/` to volumes under `00_landing`.
3. Fill in the `<...>` placeholders in the Kinesis scripts, and set up the SQL Server tables with `db_setup.sql`.
4. Run the files in folders 01, 03 and 04 as a Databricks pipeline. Run `autoloader_cleansource.py` separately as a notebook or job.
5. Run `ML_Notebook.ipynb`, then `Rule_Engine.ipynb`. Change the MLflow experiment path to one in your workspace.

## Explore further

| Topic | Where |
|---|---|
| Streaming ingestion | [`code/01_Streaming_Ingestion`](code/01_Streaming_Ingestion) |
| Database change capture | [`code/02_Sql_Server_Ingestion`](code/02_Sql_Server_Ingestion) |
| Photo ingestion | [`code/03_S3_Ingestion`](code/03_S3_Ingestion) |
| Cleaning and joining | [`code/04_Medallion_Transformation`](code/04_Medallion_Transformation) |
| Photo model and rule engine | [`code/05_Machine_Learning`](code/05_Machine_Learning) |
| Dashboard | [`code/06_Consumption`](code/06_Consumption) |

<h1 align="center">
  <img src=".github/banner.svg" alt="Insurance Claims Platform: Lakehouse claims pipeline with photo-based damage prediction" width="100%">
</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Databricks-C4281C?style=for-the-badge&logo=databricks&logoColor=white" alt="Databricks">
  <img src="https://img.shields.io/badge/Spark-BF4A12?style=for-the-badge&logo=apachespark&logoColor=white" alt="Spark">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/AWS-C2410C?style=for-the-badge" alt="AWS">
  <img src="https://img.shields.io/badge/MLflow-0277BD?style=for-the-badge&logo=mlflow&logoColor=white" alt="MLflow">
  <img src="https://img.shields.io/badge/Hugging%20Face-8A5A00?style=for-the-badge&logo=huggingface&logoColor=white" alt="Hugging Face">
</p>

A lakehouse pipeline for motor insurance claims on Databricks. It combines policy, claim and customer records with vehicle telematics and accident photos, predicts damage severity from the photos, and applies rules that flag claims for investigation. It is modelled on the Databricks *Smart Claims* demo.

![Project overview](ProjectViz.gif)

## 🔄 Pipeline

```mermaid
flowchart LR
    K["Kinesis<br/>telematics"]:::a --> B["Bronze<br/>raw"]:::d
    Q["SQL Server<br/>policies, claims, customers"]:::a --> B
    I["S3<br/>photos"]:::a --> B
    B --> SV["Silver<br/>cleaned"]:::b --> G["Gold<br/>joined"]:::c
    SV --> M["ResNet-50<br/>damage prediction"]:::e --> R["Rule engine"]:::e
    G --> R --> V["Investigation<br/>dashboard"]:::c
    classDef a fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef b fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef c fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef d fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef e fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
```

| Step | Folder | What it does |
|---|---|---|
| 1 | `code/01_Streaming_Ingestion` | Streams telematics from Kinesis into bronze (`kinesis_simple.py` keeps raw records, `kinesis_parsed.py` parses them) |
| 2 | `code/02_Sql_Server_Ingestion` | Creates the SQL Server tables and enables change tracking and CDC |
| 3 | `code/03_S3_Ingestion` | Loads claim photos, photo metadata and training images with Auto Loader |
| 4 | `code/04_Medallion_Transformation` | Bronze to silver cleaning, then silver to gold joins and aggregates |
| 5 | `code/05_Machine_Learning` | Fine-tunes `microsoft/resnet-50` to classify damage, registers it with MLflow, and runs the rule engine |
| 6 | `code/06_Consumption` | Claims investigation dashboard (the app is not uploaded yet) |

Sample inputs are in `data/`: SQL Server CSVs, telematics Parquet files, claim photos and training images.

## 🚀 Setup

1. In Unity Catalog, create the catalog `smart_claims_dev` with schemas `00_landing`, `01_bronze`, `02_silver` and `03_gold`.
2. Upload the claim photos, metadata and training images to volumes under `00_landing`.
3. Fill in the `<...>` placeholders in the Kinesis scripts.
4. Run the DLT files (`01`, `03` and `04`) in a Databricks pipeline. `autoloader_cleansource.py` is a plain Structured Streaming script, so run it as a notebook or job.
5. Run `ML_Notebook.ipynb`, then `Rule_Engine.ipynb`. Change the MLflow experiment path in the ML notebook to one in your workspace.

## 🚧 Known limitation

> [!WARNING]
> `geocode()` in `02_silver_to_gold.py` returns random coordinates to keep demo runs fast. Remove the early `return` to use real Nominatim lookups.

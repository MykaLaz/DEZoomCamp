# Module 4

This module is dedicated to the dbt skill needed to transform data within ETL/ELT processes. I will use local setup to drill the interraction with dbt and DuckDB.

## Contents
4.1. [DBT and DuckDB Installation](#41-dbt-and-duckdb-installation)\
4.2.  [DBT Project Set Up](#42-dbt-project-set-up)\
4.3. [Data Preparing](#43-data-preparing)\
4.4. [DBT Project Structure](#44-dbt-project-structure)\
4.5. [First DBT Project](#45-first-dbt-project)



### 4.1. DBT and DuckDB Installation
- I used the CLI installation:
  ```bash
  homebrew duckdb
  ```
  ```bash
  uv add dbt-duckdb
  ```
- After that let's check the dbt version:
  ```bash
  uv run dbt --version
  ```
- After that I initialised a new dbt project:
  ```bash
  uv run dbt init taxi_rides_ny
  ```
  Choose the DB you want to use during a project initilisation. DEZoomCamp suggests to use DuckDB.

### 4.2. DBT Project Set Up
Now we need to make a connection setup between our dbt project and duckDB. To this end we set up the "profiles.yml" file according to the [documentation](https://docs.getdbt.tech/docs/core/connect-data-platform/connection-profiles/).
The DEZoomCamp team presented already prepared option of the file:
```yaml
taxi_rides_ny:
  target: dev
  outputs:
    # DuckDB Development profile
    dev:
      type: duckdb
      path: taxi_rides_ny.duckdb
      schema: dev
      threads: 1
      extensions:
        - parquet
      settings:
        memory_limit: '2GB'
        preserve_insertion_order: false

    # DuckDB Production profile
    prod:
      type: duckdb
      path: taxi_rides_ny.duckdb
      schema: prod
      threads: 1
      extensions:
        - parquet
      settings:
        memory_limit: '2GB'
        preserve_insertion_order: false
```

### 4.3. Data preparing
- For further work with data we need to download them. We can easily do it using the DEZoomCamp team piece of code. Copy and paste it to your "main.py" file of the project.
```python
import duckdb
import requests
from pathlib import Path

BASE_URL = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download"

def download_and_convert_files(taxi_type):
    data_dir = Path("data") / taxi_type
    data_dir.mkdir(exist_ok=True, parents=True)

    for year in [2019, 2020]:
        for month in range(1, 13):
            parquet_filename = f"{taxi_type}_tripdata_{year}-{month:02d}.parquet"
            parquet_filepath = data_dir / parquet_filename

            if parquet_filepath.exists():
                print(f"Skipping {parquet_filename} (already exists)")
                continue

            # Download CSV.gz file
            csv_gz_filename = f"{taxi_type}_tripdata_{year}-{month:02d}.csv.gz"
            csv_gz_filepath = data_dir / csv_gz_filename

            response = requests.get(f"{BASE_URL}/{taxi_type}/{csv_gz_filename}", stream=True)
            response.raise_for_status()

            with open(csv_gz_filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"Converting {csv_gz_filename} to Parquet...")
            con = duckdb.connect()
            con.execute(f"""
                COPY (SELECT * FROM read_csv_auto('{csv_gz_filepath}'))
                TO '{parquet_filepath}' (FORMAT PARQUET)
            """)
            con.close()

            # Remove the CSV.gz file to save space
            csv_gz_filepath.unlink()
            print(f"Completed {parquet_filename}")

def update_gitignore():
    gitignore_path = Path(".gitignore")

    # Read existing content or start with empty string
    content = gitignore_path.read_text() if gitignore_path.exists() else ""

    # Add data/ if not already present
    if 'data/' not in content:
        with open(gitignore_path, 'a') as f:
            f.write('\n# Data directory\ndata/\n' if content else '# Data directory\ndata/\n')

if __name__ == "__main__":
    # Update .gitignore to exclude data directory
    update_gitignore()

    for taxi_type in ["yellow", "green"]:
        download_and_convert_files(taxi_type)

    con = duckdb.connect("taxi_rides_ny.duckdb")
    con.execute("CREATE SCHEMA IF NOT EXISTS prod")

    for taxi_type in ["yellow", "green"]:
        con.execute(f"""
            CREATE OR REPLACE TABLE prod.{taxi_type}_tripdata AS
            SELECT * FROM read_parquet('data/{taxi_type}/*.parquet', union_by_name=true)
        """)

    con.close()
```
- Now run the code using the command:
```bash
uv run python main.py
```
- The last step is to check the correctness. Go to the "taxi_rides_ny" directory and put in to CLI:
```bash
uv run dbt debug
```

### 4.4. DBT Project Structure
4.4.1. Analyses directory—is the place where you can store useful SQL scripts not exposed to the customers

4.4.2. dbt_project.yaml—the most important file in dbt. It contains configuration of the project.

4.4.3. Macros—pieces of code which allow store repeating commands and logic.

4.4.4. README.md—documentation of the dbt project.

4.4.5. Seeds—the directory to put some extra files (e.g.csv) in case you don't have enough rights.

4.4.6. Snapshots—take a picture of a table at a specific moment of time.

4.4.7. Tests—place for SQL test scripts

4.4.8. Models—a directory with recommended 3 subdirectories:
- staging—put here all SQL sources (raw tables from database), or tables with minimal cleaning steps (changing data types, names of columns, etc)
- intermediate—put there anything is not complied to "staging" or "marts" categories (e.g. complicated joins, data quality checks, etc.)
- marts—all tables for end-users purposes (e.g.dashboards)

### 4.5. First DBT Project
4.5.1. Go to the "taxi_rides_ny" directory and create directory "staging". After that create there a "sources.yaml" file inside the "staging" directory.

4.5.2. Put into the "sources.yaml" file the following code:
```yaml
version: 2

sources:
  - name: raw_data
    description: Raw data sources for NYC taxi rides
    database: taxi_rides_ny
    schema: prod
    tables:
      - name: yellow_tripdata
      - name: green_tripdata
```

4.5.3. Now lets create a "stg_green_tripdata.sql" file in the "staging" directory. Put there the following code with JinJa:
```sql
SELECT *
  FROM {{ source('raw_data','green_tripdata') }}
```
**The most important detail is not adding the ; sign at the end of your SQL query, and do not use LIMIT command!**

4.5.4. I use ZED editor instead of VSC, so I installed [zed-dbt-pane](https://github.com/WhimsicalCode/zed-dbt-pane) for watching the dbt query results. If it does not work, adjust it with some AI tools.

4.5.5. So lets make a staging pipeline. To this end, put in the "stg_green_tripdata.sql" file in the "staging" directory the following code:
```sql
-- Selecting relevant columns from the raw green trip data
SELECT
    -- identifiers
      CAST(vendorid AS INT) AS vendor_id
    , CAST(ratecodeid AS INT) AS ratecode_id
    , CAST(pulocationid AS INT) AS pickup_location_id
    , CAST(dolocationid AS INT) AS dropoff_location_id

    -- timestamps
    , CAST(lpep_pickup_datetime AS timestamp) AS pickup_datetime
    , CAST(lpep_dropoff_datetime AS timestamp) AS dropoff_datetime

    -- trip info
    , store_and_fwd_flag
    , CAST(passenger_count AS FLOAT) AS passenger_count
    , CAST(trip_distance AS FLOAT) AS trip_distance
    , CAST(trip_type AS INT) AS trip_type

    -- payment info
    , CAST(fare_amount AS NUMERIC) AS fre_amount
    , CAST(extra AS NUMERIC) AS extra
    , CAST(mta_tax AS NUMERIC) AS mta_tax
    , CAST(tip_amount AS NUMERIC) AS tip_amount
    , CAST(tolls_amount AS NUMERIC) AS tolls_amount
    , CAST(improvement_surcharge AS NUMERIC) AS improvement_surcharge
    , CAST(total_amount AS NUMERIC) AS total_amount
    , CAST(payment_type AS NUMERIC) AS payment_type
  FROM {{ source('raw_data','green_tripdata') }}
 WHERE vendorid IS NOT NULL
```
Select the code above and press "cmd+Enter": you will see the result in a zed-dbt-panel in your broeser.

4.5.6. We can do the same with yellow taxi data. Let's create a file "stg_yellow_tripdata.sql", and firstly put there the following:
```sql
SELECT
    -- identifiers
      CAST(vendorid AS INT) AS vendor_id
    , CAST(ratecodeid AS INT) AS ratecode_id
    , CAST(pulocationid AS INT) AS pickup_location_id
    , CAST(dolocationid AS INT) AS dropoff_location_id

    -- timestamps
    , CAST(tpep_pickup_datetime AS timestamp) AS pickup_datetime
    , CAST(tpep_dropoff_datetime AS timestamp) AS dropoff_datetime

    -- trip info
    , store_and_fwd_flag
    , CAST(passenger_count AS FLOAT) AS passenger_count
    , CAST(trip_distance AS FLOAT) AS trip_distance

    -- payment info
    , CAST(fare_amount AS NUMERIC) AS fre_amount
    , CAST(extra AS NUMERIC) AS extra
    , CAST(mta_tax AS NUMERIC) AS mta_tax
    , CAST(tip_amount AS NUMERIC) AS tip_amount
    , CAST(tolls_amount AS NUMERIC) AS tolls_amount
    , CAST(improvement_surcharge AS NUMERIC) AS improvement_surcharge
    , CAST(total_amount AS NUMERIC) AS total_amount
    , CAST(payment_type AS NUMERIC) AS payment_type
  FROM {{ source('raw_data','yellow_tripdata') }}
 WHERE vendorid IS NOT NULL
```

4.5.7. Now lets go to the "marts" layer of the dbt project. We need to create this directory into our "models" directory of dbt project, and inside this directory lets create:
- a file "monthly_revenue_per_locations.sql"
- a directory "reporting"

4.5.8. Let's have a look at "intermediate" layer models. We need to create "imtermediate" directory in the "models" directory to make preliminary layer before the last stage—marts.
In the "intermediate" directory we create "int_trips_unioned.sql" with the following piece of code:
```sql
WITH green_tripdata AS (
    SELECT *
      FROM {{ ref('stg_green_tripdata') }}
),
yellow_tripdata AS (
    SELECT *
      FROM {{ ref('stg_yellow_tripdata') }}
),
trips_unioned AS (
    SELECT *
      FROM green_tripdata
     UNION ALL
    SELECT *
      FROM yellow_tripdata
)
SELECT *
  FROM trips_unioned
```
To run this code successfully we need to adjust other models: "stg_yellow_tripdata.sql" and "stg_green_tripdata.sql". AS we can see, we need to add the fokkowing columns for yellow taxi:
```sql
1 AS trip_type, -- by the law the only way to order yellow taxi is on the street
0 AS ehail_fee -- the yellow taxi does not hae an ehail_fee
```
Now we run the models again from the `taxi_rides_ny` directory:
```
uv run dbt run
```

4.5.9. Also we can execute the following query in the "int_trips_unioned.sql":
```sql
SELECT DISTINCT vendor_id
  FROM trips_unioned
```
and we can see there are the values 1,2,4. According to the additional reserach there are names of vendors.
The same peculiarity we can see with "pickup_location_id"—there are only ids instead of preferable names.
- To resolve the problem we can use a dbt feature "seeds". It is not a common way to tackle such kinds of inconveniences, but it is a handy way to solve the issue in case you cannot write auxillary data to the warehouse. So let's
[download  the "taxi_zone_lookup.csv" file](https://github.com/jmperafan/data-engineering-zoomcamp/blob/main/04-analytics-engineering/taxi_rides_ny/seeds/taxi_zone_lookup.csv) and put it to the "seeds" directory.\
- Then go the `taxi_rides_ny` directory and run:
```
uv run dbt seed
```
This command will make the "taxi_zone_lookup.csv" file accessible as a dbt model.

4.5.10. Let's go to the data modeling part. The most valuable types of tables for dashboards are factual and dimensional tables which both form a "star schema".
- each row in "facts" table represent a separate business process (trip, sale, application, etc.)
- each dimension table represents represent attributes of an entity of the fact table (dimension_customers, dimension_vendors, etc.)
So let's create three files in "marts" directory:
- "fct_trips.sql"
- "dim_zoness.sql"
- "dim_vendors.sql"

In the "models/marts/dim_zones.sql" file put the following code:
```sql
WITH taxi_zone_lookup AS (
    SELECT *
     FROM {{ ref('taxi_zone_lookup') }}
), 
renamed AS (
    SELECT locationid AS location_id
        , borough 
        , zone
        , service_zone
     FROM taxi_zone_lookup
    )
SELECT *
  FROM renamed
```

4.5.11. Now let's handle the issue with unshown vendor names. To this end we will get to know "macros" dbt feature.
- Let's create there "get_vendor_names.sql" file and put there the follwoing:
```sql
{% macro get_vendor_names(vendor_id) -%}
CASE
    WHEN {{ vendor_id }} = 1 THEN 'Creative Mobile Technologies, LLC'
    WHEN {{ vendor_id }} = 2 THEN 'FeriFone Inc'
    WHEN {{ vendor_id }} = 4 THEN 'Unknown Vendor'
END
{%- endmacro %}
```
- Then put the following code to the "models/marts/dim_vendors.sql" file and put there:
```sql
WITH trips_unioned AS (
    SELECT *
      FROM {{ ref('int_trips_unioned') }}
),
vendors AS (
    SELECT DISTINCT vendor_id
        , {{ get_vendor_names('vendor_id') }} AS vendor_name
     FROM trips_unioned
)

SELECT *
  FROM vendors
```

4.5.12. Now we can see the same problem with column "payment_id" as it was with "location_id". Let's do the same steps to fix it:
- [download the "payment_type_lookup.csv" file](https://github.com/jmperafan/data-engineering-zoomcamp/blob/main/04-analytics-engineering/taxi_rides_ny/seeds/payment_type_lookup.csv)
- put this file into "taxi_rides_ny/seeds" directory
- run ```uv run dbt seed``` in the CLI
- create "models/marts/dim_payment_types.sql" file and put there the following code:
```sql
WITH payment_type_lookup AS (
    SELECT *
     FROM {{ ref('payment_type_lookup') }}
),
renamed AS (
    SELECT payment_type AS payment_type_id
        , description AS payment_type
     FROM payment_type_lookup
    )

SELECT *
  FROM renamed
```

4.5.12. Now let's go to the last mart model—"models/marts/fct_trips.sql"

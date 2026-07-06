# Module 2

This module is dedicated to making ETL/ELT pipelines using orchestration tool "Kestra".

## Contents

2.1. [Kestra](#21-kestra)\
2.2. [First ETL Pipeline](#22-first-etl-pipeline)\
2.3. [Scheduling a Pipeline](#23-scheduling-a-pipeline)\
2.4. [ELT Pipeline](#24-elt-pipeline)

### 2.1. Kestra
1. Installing neccessary tools:
   - copy the docker compose file from the [Data Engineering repository](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/docker-compose.yml)
   - go to the dicrectory with the "docker-compose.yaml" file and put the following in the CLI:
   ```bash
   docker compose up
   ```
   - wait till all images will be installed and the containers will be run
   - go to localhost:8080 and sign in to Kestra using the login and password from the "docker-compose.yaml" file
  2. Kestra key concepts:
  - Each workflow has its unique id and name. After pressing "save" it is not possible to change them. To use other id and name it is neccessary to create a new flow.
  - Each flow has different tasks with its id and type. Tasks can be changed inside of a flow.
  - Inputs are optional and allow to use data before starting a flow after pressing "Execution" button
  - Variables are also optional and allow to use input data with some goals at the workflow (as it is in programming). Examples:
    - {{inputs.name_of_input}}—input something at the moment
    - vars.variable_name—use a variable multiple times
    - render.vars.variable_name—to render some information for putting the variable value upon
  - pluginDefaults are optional and allow to set up the properties for different tasks in one place
  - trigger is a required argument and allows to set up the event to start a flow
  - cincurrency is optional and allow to set up the number of instances of the flow running at the same time; and what they should do if they are running simultaneously 
  3. Underhood ketsra processing of python code:
  Ketsra uses docker container to execute python code, so you can make a container with all neccessary dependencies to provide reproducibility.
  - Ketsra takes a command to execute a flow with python code
  - Creates a docker container on the machine where kestra is also installed
  - Uses docker file you descrined in a flow to create a container
  - Runs the code in the container
  - Returns you results of the executin
  - Container is destroyed

  ### 2.2. First ETL Pipeline
2.2.1. Execution of prepared workflow:
- Create a new flow in Kestra
- Put there the prepared flow if DEZoomCamp ["03_getting_started_data_pipeline.yaml"](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/flows/03_getting_started_data_pipeline.yaml) and save it
-  Execute the pipeline
-  Study the outputs of the pipeline
2.2.2. Building your own first pipeline:
2.2.2.1. We have datasets with yellow and green taxes, and for each of them there is a choice for a month and a year. So it defines three inputs for kestra before execuyiom:
- type of taxi
- month
- year
```yaml
id: 04_postgres_taxi
namespace: zoomcamp
description: |
  The CSV Data used in the course: https://github.com/DataTalksClub/nyc-tlc-data/releases

inputs:
  - id: taxi
    type: SELECT
    displayName: Select taxi type
    values: [yellow, green]
    defaults: green

  - id: year
    type: SELECT
    displayName: Select year
    values: ["2019", "2020"]
    defaults: "2019"

  - id: month
    type: SELECT
    displayName: Select month
    values: ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
    defaults: "01"
```
2.2.2.2. Now we also need to make a string for downloading chosen dataset from a repository, as well as to define the telic table in our database for data loading. Also we need to make a variable "data" to have a quick access to extracted data. So now we need to make variables:
```yaml
variables:
  file: "{{inputs.taxi}}_tripdata_{{inputs.year}}-{{inputs.month}}.csv"
  staging_table: "public.{{inputs.taxi}}_tripdata_staging"
  table: "public.{{inputs.taxi}}_tripdata"
  data: "{{outputs.extract.outputFiles[inputs.taxi ~ '_tripdata_' ~ inputs.year ~ '-' ~ inputs.month ~ '.csv']}}"
```
2.2.2.3. The next step is to write an extraction process. To this end we firstly attach labels to the tasks to see the outcomes of each one:
```yaml
tasks:
  - id: set_label
    type: io.kestra.plugin.core.execution.Labels
    labels:
      file: "{{render(vars.file)}}"
      taxi: "{{inputs.taxi}}"
```
2.2.2.4. Now we will describe tasks:
- task "extract" to download and extract data from the csv file:
```yaml
- id: extract
    type: io.kestra.plugin.scripts.shell.Commands
    outputFiles:
      - "*.csv"
    taskRunner:
      type: io.kestra.plugin.core.runner.Process
    commands:
      - wget -qO- https://github.com/DataTalksClub/nyc-tlc-data/releases/download/{{inputs.taxi}}/{{render(vars.file)}}.gz | gunzip > {{render(vars.file)}}
```
- task "if_green_taxi" will be executed only if the color of chosen taxi is green
```yaml
- id: if_green_taxi
    type: io.kestra.plugin.core.flow.If
    condition: "{{inputs.taxi == 'green'}}"
    then:
      - id: green_create_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          CREATE TABLE IF NOT EXISTS {{render(vars.table)}} (
              unique_row_id          text,
              filename               text,
              VendorID               text,
              lpep_pickup_datetime   timestamp,
              lpep_dropoff_datetime  timestamp,
              store_and_fwd_flag     text,
              RatecodeID             text,
              PULocationID           text,
              DOLocationID           text,
              passenger_count        integer,
              trip_distance          double precision,
              fare_amount            double precision,
              extra                  double precision,
              mta_tax                double precision,
              tip_amount             double precision,
              tolls_amount           double precision,
              ehail_fee              double precision,
              improvement_surcharge  double precision,
              total_amount           double precision,
              payment_type           integer,
              trip_type              integer,
              congestion_surcharge   double precision
          );
```
- In order to create a table in a database, we need to connect to the db
```yaml
pluginDefaults:
  - type: io.kestra.plugin.jdbc.postgresql
    values:
      url: jdbc:postgresql://pgdatabase:5432/ny_taxi
      username: root
      password: root
```
2.2.2.5. Now we can see there are no data in a table we have created since we did have not added them yet. So we need to create an additional "staging table" and later to merge the data from two created tables. So we are to be confident the table is clean before adding new data:
```yaml
- id: green_create_staging_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          CREATE TABLE IF NOT EXISTS {{render(vars.staging_table)}} (
              unique_row_id          text,
              filename               text,
              VendorID               text,
              lpep_pickup_datetime   timestamp,
              lpep_dropoff_datetime  timestamp,
              store_and_fwd_flag     text,
              RatecodeID             text,
              PULocationID           text,
              DOLocationID           text,
              passenger_count        integer,
              trip_distance          double precision,
              fare_amount            double precision,
              extra                  double precision,
              mta_tax                double precision,
              tip_amount             double precision,
              tolls_amount           double precision,
              ehail_fee              double precision,
              improvement_surcharge  double precision,
              total_amount           double precision,
              payment_type           integer,
              trip_type              integer,
              congestion_surcharge   double precision
          );

      - id: green_truncate_staging_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          TRUNCATE TABLE {{render(vars.staging_table)}};
```
- Now we can add data into teh staging table:
```yaml
- id: green_copy_in_to_staging_table
        type: io.kestra.plugin.jdbc.postgresql.CopyIn
        format: CSV
        from: "{{render(vars.data)}}"
        table: "{{render(vars.staging_table)}}"
        header: true
        columns: [VendorID,lpep_pickup_datetime,lpep_dropoff_datetime,store_and_fwd_flag,RatecodeID,PULocationID,DOLocationID,passenger_count,trip_distance,fare_amount,extra,mta_tax,tip_amount,tolls_amount,ehail_fee,improvement_surcharge,total_amount,payment_type,trip_type,congestion_surcharge]
```
2.2.2.6. Now we can see there is a column "unique row id" in the database, but the value is null. It happened because we did not specify what to do with this newly added column. So we need to transform the data:
```yaml
- id: green_add_unique_id_and_filename
      type: io.kestra.plugin.jdbc.postgresql.Queries
      sql: |
        UPDATE {{render(vars.staging_table)}}
        SET 
          unique_row_id = md5(
            COALESCE(CAST(VendorID AS text), '') ||
            COALESCE(CAST(lpep_pickup_datetime AS text), '') || 
            COALESCE(CAST(lpep_dropoff_datetime AS text), '') || 
            COALESCE(PULocationID, '') || 
            COALESCE(DOLocationID, '') || 
            COALESCE(CAST(fare_amount AS text), '') || 
            COALESCE(CAST(trip_distance AS text), '')      
          ),
          filename = '{{render(vars.file)}}';
```
2.2.2.7. So lets merge data from these two tables:
```yaml
- id: green_merge_data
       type: io.kestra.plugin.jdbc.postgresql.Queries
       sql: |
         MERGE INTO {{render(vars.table)}} AS T
         USING {{render(vars.staging_table)}} AS S
         ON T.unique_row_id = S.unique_row_id
         WHEN NOT MATCHED THEN
           INSERT (
             unique_row_id, filename, VendorID, lpep_pickup_datetime, lpep_dropoff_datetime,
             store_and_fwd_flag, RatecodeID, PULocationID, DOLocationID, passenger_count,
             trip_distance, fare_amount, extra, mta_tax, tip_amount, tolls_amount, ehail_fee,
             improvement_surcharge, total_amount, payment_type, trip_type, congestion_surcharge
           )
           VALUES (
             S.unique_row_id, S.filename, S.VendorID, S.lpep_pickup_datetime, S.lpep_dropoff_datetime,
             S.store_and_fwd_flag, S.RatecodeID, S.PULocationID, S.DOLocationID, S.passenger_count,
             S.trip_distance, S.fare_amount, S.extra, S.mta_tax, S.tip_amount, S.tolls_amount, S.ehail_fee,
             S.improvement_surcharge, S.total_amount, S.payment_type, S.trip_type, S.congestion_surcharge
           );
```
2.2.2.8. Now we need to do the same with yellow taxi data with few changes according to the data columns:
```yaml
- id: if_yellow_taxi
    type: io.kestra.plugin.core.flow.If
    condition: "{{inputs.taxi == 'yellow'}}"
    then:
      - id: yellow_create_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          CREATE TABLE IF NOT EXISTS {{render(vars.table)}} (
              unique_row_id          text,
              filename               text,
              VendorID               text,
              tpep_pickup_datetime   timestamp,
              tpep_dropoff_datetime  timestamp,
              passenger_count        integer,
              trip_distance          double precision,
              RatecodeID             text,
              store_and_fwd_flag     text,
              PULocationID           text,
              DOLocationID           text,
              payment_type           integer,
              fare_amount            double precision,
              extra                  double precision,
              mta_tax                double precision,
              tip_amount             double precision,
              tolls_amount           double precision,
              improvement_surcharge  double precision,
              total_amount           double precision,
              congestion_surcharge   double precision
          );

      - id: yellow_create_staging_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          CREATE TABLE IF NOT EXISTS {{render(vars.staging_table)}} (
              unique_row_id          text,
              filename               text,
              VendorID               text,
              tpep_pickup_datetime   timestamp,
              tpep_dropoff_datetime  timestamp,
              passenger_count        integer,
              trip_distance          double precision,
              RatecodeID             text,
              store_and_fwd_flag     text,
              PULocationID           text,
              DOLocationID           text,
              payment_type           integer,
              fare_amount            double precision,
              extra                  double precision,
              mta_tax                double precision,
              tip_amount             double precision,
              tolls_amount           double precision,
              improvement_surcharge  double precision,
              total_amount           double precision,
              congestion_surcharge   double precision
          );

      - id: yellow_truncate_staging_table
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          TRUNCATE TABLE {{render(vars.staging_table)}};

      - id: yellow_copy_in_to_staging_table
        type: io.kestra.plugin.jdbc.postgresql.CopyIn
        format: CSV
        from: "{{render(vars.data)}}"
        table: "{{render(vars.staging_table)}}"
        header: true
        columns: [VendorID,tpep_pickup_datetime,tpep_dropoff_datetime,passenger_count,trip_distance,RatecodeID,store_and_fwd_flag,PULocationID,DOLocationID,payment_type,fare_amount,extra,mta_tax,tip_amount,tolls_amount,improvement_surcharge,total_amount,congestion_surcharge]

      - id: yellow_add_unique_id_and_filename
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          UPDATE {{render(vars.staging_table)}}
          SET 
            unique_row_id = md5(
              COALESCE(CAST(VendorID AS text), '') ||
              COALESCE(CAST(tpep_pickup_datetime AS text), '') || 
              COALESCE(CAST(tpep_dropoff_datetime AS text), '') || 
              COALESCE(PULocationID, '') || 
              COALESCE(DOLocationID, '') || 
              COALESCE(CAST(fare_amount AS text), '') || 
              COALESCE(CAST(trip_distance AS text), '')      
            ),
            filename = '{{render(vars.file)}}';

      - id: yellow_merge_data
        type: io.kestra.plugin.jdbc.postgresql.Queries
        sql: |
          MERGE INTO {{render(vars.table)}} AS T
          USING {{render(vars.staging_table)}} AS S
          ON T.unique_row_id = S.unique_row_id
          WHEN NOT MATCHED THEN
            INSERT (
              unique_row_id, filename, VendorID, tpep_pickup_datetime, tpep_dropoff_datetime,
              passenger_count, trip_distance, RatecodeID, store_and_fwd_flag, PULocationID,
              DOLocationID, payment_type, fare_amount, extra, mta_tax, tip_amount, tolls_amount,
              improvement_surcharge, total_amount, congestion_surcharge
            )
            VALUES (
              S.unique_row_id, S.filename, S.VendorID, S.tpep_pickup_datetime, S.tpep_dropoff_datetime,
              S.passenger_count, S.trip_distance, S.RatecodeID, S.store_and_fwd_flag, S.PULocationID,
              S.DOLocationID, S.payment_type, S.fare_amount, S.extra, S.mta_tax, S.tip_amount, S.tolls_amount,
              S.improvement_surcharge, S.total_amount, S.congestion_surcharge
            );
```
2.2.2.9. And the last step is to purge downloaded files:
```yaml
pluginDefaults:
  - type: io.kestra.plugin.jdbc.postgresql
    values:
      url: jdbc:postgresql://pgdatabase:5432/ny_taxi
      username: root
      password: root
```
- Or if you want to use the downloaded files again for pipeline execution you can enable cash option:
```yaml
- id: extract
  type: io.kestra.plugin.scripts.shell.Commands
  outputFiles:
    - "*.csv"
  taskCashe:
    enabled: true
...
```

### 2.3. Scheduling a pipeline
Instead of typing manually month and year of desired dataset for exctracting, we will introduce triggers. The triggers are based on the taxi colors: yellow and green.
- So we define only one instance is allowed to be executed simultaneously, and have only one input:
```yaml
concurrency:
  limit: 1

inputs:
  - id: taxi
    type: SELECT
    displayName: Select taxi type
    values: [yellow, green]
    defaults: yellow
```
- Based on the chosen taxi color, we will download the dataset for a specific date:
```yaml
variables:
  file: "{{inputs.taxi}}_tripdata_{{trigger.date | date('yyyy-MM')}}.csv"
  staging_table: "public.{{inputs.taxi}}_tripdata_staging"
  table: "public.{{inputs.taxi}}_tripdata"
  data: "{{outputs.extract.outputFiles[inputs.taxi ~ '_tripdata_' ~ (trigger.date | date('yyyy-MM')) ~ '.csv']}}"
```
- The triggers are the follwoing, meaning the green dataset is loaded once a month at 9 AM, and yellow is also once a month at 10 AM to not clash each other:
```yaml
triggers:
  - id: green_schedule
    type: io.kestra.plugin.core.trigger.Schedule
    cron: "0 9 1 * *"
    inputs:
      taxi: green

  - id: yellow_schedule
    type: io.kestra.plugin.core.trigger.Schedule
    cron: "0 10 1 * *"
    inputs:
      taxi: yellow
```
- The time is in UTC, so in Ketsra you can autimatically see the execution local date and time. The only you need to do is to wait till the specified date and time.
- Also to automatically download and the datasets for previous months we can use backfill settig up. For these purposes we need to select the period of time covering the trigger date and time as well, and the pipeline will execute the pipeline for the datasets that were not downloaded before the set up date and time. The data will be added to the table in the databse

### 2.4. ELT Pipeline
To make an ELT pipeline we will use Yandex Cloud. We can reuse already existed service account "terraform-runner" from Module 1.
2.4.1. Now we need to make a secret in Ketsra for creating an object storage where we will put a bucket in as a datalake analogue:
- Create ".env_encoded" file to set up kestra secrets in your Module 2 project (do not forget to put it into ".gitignore" file)
- Now we need to prepare the JSON key given for a service account. We can reuse the service account "terraform-runner" created in Module 1. To do this we encode the service account key to the line with BASE64 encryption (I am MacOS user):
```
cat path/to/file/with/key.json | base64 -b 0
```
- Copy the given line in the terminal
- Go to the ".env_encoded" file and put there the encrypted line. Kestra requires to start the secret variables with prefix `SECRET_`.\
For example, I used `SECRET_YC_SA_KEY=your-encrypted-line`
- I also added secrets for my cloud id and folder id, as well as created static key for access to Yandex Storage Object
- Now go to the "docker-compose.yaml" file and find service "kestra"
- Put under "volumes" section a new section "env_file"
- put there ".env_encoded" file
```yaml
kestra:
    image: kestra/kestra:v1.1
    pull_policy: always
    # Note that this setup with a root user is intended for development purpose.
    # Our base image runs without root, but the Docker Compose implementation needs root to access the Docker socket
    # To run Kestra in a rootless mode in production, see: https://kestra.io/docs/installation/podman-compose
    user: "root"
    command: server standalone
    volumes:
      - kestra_data:/app/storage
      - /var/run/docker.sock:/var/run/docker.sock
      - kestra_tmp:/tmp/kestra-wd
    env_file:
      - .env_encoded
```
- Up the compose file again
2.4.2. Now go to the kestra and create a new flow based on [06_gcp_kv.yaml]("https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/flows/06_gcp_kv.yaml)\
My flow is called "06_yc_kv", and it has the follwoing structure:
```yaml
id: 06_ycp_kv
namespace: zoomcamp

tasks:
  - id: yc_cloud_id
    type: io.kestra.plugin.core.kv.Set
    key: YC_CLOUD_ID
    kvType: STRING
    value: {{SECRET_YCLOUD}}

  - id: yc_folder_id
    type: io.kestra.plugin.core.kv.Set
    key: YC_FOLDER_ID
    kvType: STRING
    value: {{SECERT_YFOLDER}}

  - id: ycp_location
    type: io.kestra.plugin.core.kv.Set
    key: YC_ZONE
    kvType: STRING
    value: ru-central1-a

  - id: ycp_bucket_name
    type: io.kestra.plugin.core.kv.Set
    key: YCS_BUCKET_NAME
    kvType: STRING
    value: ny-taxi-bucket

  - id: ycp_dataset
    type: io.kestra.plugin.core.kv.Set
    key: YC_DATASET
    kvType: STRING
    value: ny-taxi-dataset
```
2.4.3. The next step is to create a workflow to set up a Yndex Storage Object with a bucket as a datalake. An example is in [07_gcp_setup.yaml](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/flows/07_gcp_setup.yaml). Unfortunatelly, there is no a plugin to create resources in Yandex Cloud via Kestra, so I will do it using Terraform. I am using Module 1 settings to do it.

2.4.4. Now, after creation of a bucket, I need to create a workflow based on [08_gcp_taxi](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/flows/08_gcp_taxi.yaml). We will use some kv in our flow variables and secrets.
```yaml
id: 08_yc_taxi
namespace: zoomcamp
description: |
  The CSV Data used in the course: https://github.com/DataTalksClub/nyc-tlc-data/releases
  Загрузка в Yandex Object Storage

inputs:
  - id: taxi
    type: SELECT
    displayName: Select taxi type
    values: [yellow, green]
    defaults: green

  - id: year
    type: SELECT
    displayName: Select year
    values: ["2019", "2020"]
    defaults: "2019"
    allowCustomValue: true

  - id: month
    type: SELECT
    displayName: Select month
    values: ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
    defaults: "01"

variables:
  file: "{{inputs.taxi}}_tripdata_{{inputs.year}}-{{inputs.month}}.csv"
  yc_file: "s3://{{kv('YC_BUCKET_NAME')}}/{{vars.file}}"
  yc_path: "s3://{{kv('YC_BUCKET_NAME')}}/{{vars.file}}"
  table_name: "{{kv('YC_DATASET')}}_{{inputs.taxi}}_tripdata_{{inputs.year}}_{{inputs.month}}"
  data: "{{outputs.extract.outputFiles[inputs.taxi ~ '_tripdata_' ~ inputs.year ~ '-' ~ inputs.month ~ '.csv']}}"

tasks:
  - id: set_label
    type: io.kestra.plugin.core.execution.Labels
    labels:
      file: "{{render(vars.file)}}"
      taxi: "{{inputs.taxi}}"

  - id: extract
    type: io.kestra.plugin.scripts.shell.Commands
    outputFiles:
      - "*.csv"
    taskRunner:
      type: io.kestra.plugin.core.runner.Process
    commands:
      - wget -qO- https://github.com/DataTalksClub/nyc-tlc-data/releases/download/{{inputs.taxi}}/{{render(vars.file)}}.gz | gunzip > {{render(vars.file)}}

  - id: upload_to_yc
    type: io.kestra.plugin.minio.Upload
    accessKeyId: "{{secret('SECRET_YC_SA_STATIC_KEY_ID')}}"
    secretKeyId: "{{secret('SECRET_YC_SA_STATIC_KEY')}}"
    endpoint: "https://storage.yandexcloud.net"
    bucket: "{{kv('YCS_BUCKET_NAME')}}"
    from: "{{render(vars.data)}}"
    key: "{{render(vars.file)}}"

  - id: purge_files
    type: io.kestra.plugin.core.storage.PurgeCurrentExecutionFiles
    description: If you'd like to explore Kestra outputs, disable it.
    disabled: false
```
**There are mo problems to create a transformation process in the ELT pipeline.**

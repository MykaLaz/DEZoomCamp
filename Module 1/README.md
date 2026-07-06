# Module 1

This module is made as a workshop to:
- familiarise with [Docker and Docker Compose](https://docs.docker.com/get-started/workshop/)
- run Postgres18 as a container on your host machine
- process the [NY taxi dataset](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) to make a pipline
- add [NY taxi dataset](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) to the containerised Postgres18 using the pipline
- make a compose file to run the postgres-18 with pgadmin, then ingest data via pipeline into the database
- familiarise with cloud services: Yandex Cloud and Terraform

## Contents
1.1. [Docker](#11-docker)\
&nbsp;&nbsp;&nbsp;&nbsp;1.1.1. [Content of Docker Container "ubuntu"](#111-content-of-docker-container-ubuntu)\
&nbsp;&nbsp;&nbsp;&nbsp;1.1.2. [Content of Docker Container "python"](#112-content-of-docker-container-python)\
&nbsp;&nbsp;&nbsp;&nbsp;1.1.3. [Stateless of Docker](#113-stateless-of-docker)\
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1.1.3.1. [Named Volumes](#1131-named-volumes)\
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1.1.3.1. [Bind Mount](#1132-bind-mount)\
&nbsp;&nbsp;&nbsp;&nbsp;1.1.4. [Content of Docker Container "postgres-18"](#114-content-of-docker-container-postgres-18)\
1.2. [UV](#12-uv)\
1.3. [Data Processing](#13-data-processing)\
1.4. [Pipeline](#14-pipeline)\
1.5. [Dockerfile and Docker Compose](#15-dockerfile-and-docker-compose)\
&nbsp;&nbsp;&nbsp;&nbsp;1.5.1. [Dockerfile](#151-dockerfile)\
&nbsp;&nbsp;&nbsp;&nbsp;1.5.2. [Docker Network](#152-docker-network)\
&nbsp;&nbsp;&nbsp;&nbsp;1.5.3. [Docker Compose](#153-docker-compose)\
1.6. [Cloud Services](#16-cloud-services)
------------------------------------------------

Here is the final structure of the workshop for understanding the flow:
![picture/Workshop.pdf](Workshop-structure.png)

### 1.1. Docker

- The first step is to install Docker to your local machine.
- Then complete the first mini-workshop about Docker to understand the idea of containerisation (*starts at 09:30*).

First two sections are only for demonstration purposes to show docker opportunities and to get familiar with the syntax.\
*In my opinion, it is better to watch a video on YouTube about the idea of the Docker where you can grasp the basics of this technology and understand the reason why people use it almost everywhere nowadays.\
P.S.\
I can recommend this [video](https://www.youtube.com/watch?v=0oke9VfRt2M) of Vald Mishustin. Thank you, Vlad, your content is amazing!*

Basically, Docker puts your application to the container. The containerisation isolates everything you have inside a container from your host machine. It allows you to copy the prepared version of your application to other machines without troubles and, the most important thing, without copying the complete OS to other host machines.

#### 1.1.1. Content of Docker Container "ubuntu"
1. Ubuntu (latest version)
   In order to download the image of ubuntu you need to put into your terminal:
   ```bash
   docker run --name ubuntu ubuntu
   ```
   which means you download a new image if it is not downloaded yet (`docker run ubuntu`)\
   and give your new container name "ubuntu" (`--name ubuntu`). 

2. Python (latest version)
   In order to check whether your ubuntu has python you need to execute the following commands:
   - check whether your "ubuntu" container is running by the following command:
     ```bash
     docker ps -a`
     ```
     It should show STATUS is Up... where NAMES is equal to "ubuntu"
   - if it is not running yet, just type the following command, otherwise go to step 3
     ```bash
     docker start ubuntu
     ```
   - type the following command to execute the interactive terminal into your container with name "ubuntu". It gives you access to the terminal of ubuntu inside the container
     ```bash
     docker exec -it ubuntu bash
     ```
   - type the following command—it gives commands to your ubuntu for updating your packages of OS and install the latest version of python3. In my case it is python 3.14.4
     In order to leave the container terminal and just go to your host machine terminal you need to push Ctrl+Q+P
     ```bash
     apt update
     apt install python3
     ```

#### 1.1.2. Content of Docker Container "python"
1. Debian OS (truncated version only for launching python)
2. Python (version 3.13.11)\
   In order to install a container you type into terminal:
   ```bash
   docker run -it --name python python:3.13.11-slim
   ```
   After an installation you will see a python console `>>>`, so you can interact with python.\
   But if you want to have access to the Debian OS via CLI, you need to open a new exemplar of terminal and type:
   ```bash
   docker exec -it python bash
   ```

#### 1.1.3. Stateless of Docker
Every time you restart your container, it will preserve the initial state which was exactly after its first installation.\
It means even if you create files into ubuntu OS container, for example, the container will not preserve these files after removing and rerunning of the container.\
In order to preserve files, you need to allocate space on your host machine. This space is called "Volume" in Docker.

##### 1.1.3.1. Named Volumes
   These volumes are completely ruled by the docker program.\
   In order to create a specific volume with custom name you need to type:
   ```bash
   docker volume create my_volume_name
   ```
   This command will allocate space on your host machine to store the data.

   **This way is used for production to allow more flexible flow of control**.

##### 1.1.3.2. Bind Mount
These volumes are completely ruled by your host machine, and you have access to them without docker. Also, you allocate specific space to store the data on your host machine.\
In order to create such a volume you need to put an absolute path to the volume after a key `-v` when you create a container:
```bash
...-v /Users/MykaLaz/Desktop/my_docker_data:/workspace
```
*P.S.
Part `:/workspace` is a working directory inside a container. We will cover it a bit later.*
\
**This way is used only for development to control the changes**.

#### 1.1.4. Content of Docker Container "postgres-18"
In order to run a PostgreSQL 18 database in a container we use the following command:
```bash
docker run --name postgres-18 \
-e POSTGRES_USER="root" \ # name of the user
-e POSTGRES_PASSWORD="root" \ # password for the db access
-e POSTGRES_DB='ny_taxi' \ # name of the db
-v ny_taxi_postgres_data:/var/lib/postgresql \ # name of the volume
-p 5433:5432 \ # host_port: app_port
postgres:18 # image of the db
```

### 1.2. UV
1. UV is a package manager and is a very useful tool to handle your python projects.
   In order to create a virtual environment just go to the project folder and type:
   ```bash
   uv init your_project_name
   ````
   This will create not only .venv\ folder with your environment (include it in .gitignore), but also:
   - .python-version file with python version used in the project
   - pyproject.toml file with required, i.e. minimal versions of the environment packages
   - uv.lock file with versions of packages used in the project
   - .gitignore file
   - main.py file with the executable python script

   In order to run any script using your specific environment, go to the project folder and just type:
   ```bash
   uv run script-file.py
   ```
   In order to add packages to the environment, just type:
   ```bash
   uv add package-name another-package-name...
   ```
   In order to add development dependencies (e.g.jupyter), just type:
   ```bash
   uv add --dev jupyter
   ```
   Development dependencies (`--dev`) are not synchronised in other projects for code reproducibility.

2. For connection to the database "ny_taxi" in postgres-18 Container via cli we use:
   ```bash
   uv run pgcli -h localhost -p 5433 -u root -d ny_taxi
   ```
   where 
   `-h` is a key for host identification
   `-p` is a key for host port identification
   `-u` is a key for user identification
   `-d` is a key for database identification

   For identification tables in the database we need to type inside the pgcli:
   ```pgcli
   \dt
   ```
   In order to end the pgcli just print Ctrl+D.

### 1.3. Data Processing
For starting jupyter notebook using the environment from .venv\ just type the following command:
```bash
uv run jupyter notebook
```
Then click on the "New" button in the right top, and name this file as "NY_taxi_dataset_processing", for example.\
Follow the ["NY_Taxi_dataset_processing.ipynb"](./NY_Taxi_dataset_processing.ipynb) notebook further.

### 1.4. Pipeline
After completions of the notebook ["NY_Taxi_dataset_processing.ipynb"](./NY_Taxi_dataset_processing.ipynb), we will do the same but more automatically. This is called pipline.
1. Making a pipline which can be run as the script by the command:
   ```bash
   uv run python pipeline.py
   ```
   To this end:
   - Create a [pipeline.py](./pipeline.py) file in the project folder. 
   - Firstly import all packages as we used in the notebook. 
   - Add all variables you will use in your script: including parameters in the path to the data to define freely the year and the month of the dataset in the future. 
   - Wrap the script into the function with name `run`
   - Check the function runs only when the script is run as an independent file. If it was imported in other files, the function should not to be executed (last two rows)
2. Making a pipeline which can be run from the cli with input parameters.\
   To this end we will use the [Click](https://click.palletsprojects.com/en/stable/) python package.\
   In order to use the cli interaction with pipline just type the following command:
   ```bash
   uv run python pipeline_cli.py 2015 1 '/Users/marinalazareva/Documents/Data Engineering/DEZoomCamp/Module 1/yellow_tripdata_2015-01.csv'
   ```
   In order to get help about possible options use the following command:
   ```bash
   uv run python pipeline_cli.py --help
   ```

### 1.5. Dockerfile and Docker Compose
#### 1.5.1. Dockerfile
Now we can build a container with our prepared pipeline_cli.py.
1.1. Determine the base image for our pipeline container:
```dockerfile
FROM python:3.13.11-slim
```
1.2. After that we copy the image of the uv package from the GitHub container registry inside /bin:
```dockerfile
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/
```
1.3. Further we will define the working directory inside our pipeline container:
```dockerfile
WORKDIR /nypipeline
```
1.4. Next step is to determine the arguments for the environment in the container:
```dockerfile
ENV PATH="/nypipeline/.venv/bin/:$PATH"
```
1.5. After that we copy files with the working environment into the current workdir in the container:
```dockerfile
COPY "project.toml" ".python-version" "uv.lock" ./ 
```
1.6. Creates the working uv environment in the container:
```dockerfile
RUN uv sync --locked
```
1.7. Now lets copy the executable pipeline script from the project file "pipeline_cli.py" into the container file "pipeline_cli.py":
```dockerfile
COPY pipeline_cli.py pipeline_cli.py
```
1.8. The last command will execute the following scripts after running:
```dockerfile
ENTRYPOINT ["python", "pipeline_cli.py"]
```
In order to build the container, type the following:
```bash
docker build -t ny_pipeline:cli_version .
```
And for creating a container type:
```bash
docker run --name ingestion_pipeline \      
-v "$(pwd):/data" \
ny_taxi_pipeline:cli_version \
2015 1 /data/yellow_tripdata_2015-01.csv
```

#### 1.5.2. Docker Network
Now we have a container, but it cannot ingest data as a running container into the postgres as another running container. It happens, because the containers do not see each other since they are completely isolated.\
To resolve this issue we need to make a connection between two containers—make a network.
1. Create a network with name "pipenet" by the following command:
   ```bash
   docker network create pipenet
   ```
2. Then connect the "postgres-18" container to the network when it is to start:
   ```bash
   docker start postgres-18 \
   docker network connect pipenet postgres-18
   ```
3. After that we need to connect the "ingestion_pipeline" container to our network:
   ```bash
   docker network connect pipenet ingestion_pipeline
   ```
   ***P.S.It is better to create a network when you create a container. It allows you to execute connection once and after reuse it without specifically defining it every time you start the container.***

4. Since now each container has its own IP, then we can define it using the container's name or directly their IPs.\
   We remember that "ingestion_pipeline" container makes a connection to the "postgres-18", and now the postgres container is not on local host, it has its own IP, and in the "ingestion_pipeline" we need to define host in variable db_host="postgres-18"\
   Also we remember in the pipeline_cli.py by the default db_post=5433 for db on localhost. But now we need to specify the db_post=5432 since "postgres-18" container uses this port.\
   We need to rebuild our "ingestion_pipeline" container:
   ```bash
   docker run \
   --name ingestion_pipeline \
   --network pipenet \
   -v "$(pwd):/data" \
   ny_taxi_pipeline:cli_version \
   2015 1 /data/yellow_tripdata_2015-01.csv \
   --db-host postgres-18 \
   --db-port 5432
   ```
#### 1.5.3. Docker Compose
In order to make a multiconatiner application, we need to use Docker Compose.
1. Firstly make "pgAdmin" container on the same network as "postgres-18" container:
   ```bash
   docker run --name pgAdmin \
   -e PGADMIN_DEFAULT_EMAIL="admin@admin.com" \
   -e PGADMIN_DEFAULT_PASSWORD="root" \
   -v pgAdmin_data:/var/lib/pgadmin \
   -p 8085:80 \
   --network=pipenet \
   dpage/pgadmin4
   ```
   - So just go to the browser, type into address line the following: `localhost:8085`
   - Input your login "admin@admin.com" and password "root"
   - Create a new server with name "pg"
   - Set up the connection parameters:
   - host: postgres-18
     - user: root
     - password: root
     
2. Now we need to make a docker compose file to start the whole application by one command.\
   To this end look at the [docker-compose file](./docker-compose.yaml). \
    2.1. Remove "postgres-18","pgAdmin" and "ingestion_pipeline" containers firstly.\
    2.2. Type in the terminal to run "postgres-18" and "pgAdmin" containers:
    ```bash
    docker-compose up
    ```
    2.3. Then in a new terminal start the ingestion pipeline container:
    ```bash
    docker run \
    --name ingestion_pipeline \
    --network module1_pipenet \
    -v "$(pwd):/data" \
    ny_taxi_pipeline:cli_version \
    2015 1 /data/yellow_tripdata_2015-01.csv \
    --db-host postgres-18 \
    --db-port 5432
   ```
   2.4. Open the browser pgadmin, once again enter the server credentials\
   2.5. Execute the following script:
   ```sql
   SELECT * 
     FROM yellow_taxi_data
    LIMIT 10; 
    ```
### 1.6. Cloud Services
I will use Yandex Cloud services instead of GCP.
1. I recommend free [course](https://yandex.cloud/ru/training/base?from=training-pro) to get to know the platform from Yandex. The course is free, but you need to pay for using the services. Fortunately, there is a start grant for education purporses for two months.
2. To start using Yandex Cloud service we need to make a personal account, then create an organisation with a cloud. By default you will have a "default" catalogue. 
3. Go to the catalogue and choose "create a service account". After that give your new account name "terraform-runner: and define roles:
   - compute.admin (analogue for Compute Engine in GCP)
   - storage.admin (analogue for GCP Bucket)
   - yq.admin (analogue for BigQuery in GCP)
4. Go to the Yandex Console and choose your new service account "terraform-runner". Up right you will see a button "Create a new key" -> "Create an authorised key". Choose the encryption algorithm and click "Create". Download the keys.
5. [Download a terraform client](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/01-docker-terraform/terraform) and install it to your local machine.
6. Now create a terraform directory.
   - Into this directory create a configuration file "main.tf" on your local machine and put there:
    ```terraform
    terraform {
      required_providers {
        yandex = {
          source = "yandex-cloud/yandex"
        }
      }
      required_version = ">= 0.13"
    }
    
    provider "yandex" {
      service_account_key_file = var.service_account_key_file
      cloud_id                 = var.cloud_id
      folder_id                = var.folder_id
      zone                     = var.zone
    }
    
    # Here we define resource configuration
    resource "yandex_storage_bucket" "ny_taxi_bucket" {
      bucket                = var.ycs_bucket_name
      force_destroy         = true
      default_storage_class = var.ycs_storage_class
    
      lifecycle_rule {
        id      = "abort-incomplete-multipart-upload"
        enabled = true
    
        abort_incomplete_multipart_upload_days = 1
      }
    }
    ```
  - Create in "terraform" directory another directory where you will put your cloud service account keys to.
- Create a "variables.tf" file and put it into "terraform" directory. Put into "variables.tf" file the following:
```terraform
variable "service_account_key_file" {
  description = "Path to the authorised key of my Yandex Service Account"
  type        = string
  sensitive   = true
}

variable "cloud_id" {
  description = "ID of the cloud where catalogue will be created"
  type        = string
}

variable "folder_id" {
  description = "ID of the catalogue where resources will be created"
  type        = string
}

variable "zone" {
  description = "Data centre location"
  default     = "ru-central1-a"
}


variable "dataset_name" {
  description = "Name of the loaded to the Cloud dataset"
  default     = "ny-taxi-dataset"
}

variable "ycs_bucket_name" {
  description = "Storage bucket name"
  default     = "ny-taxi-bucket"
}

variable "ycs_storage_class" {
  description = "Bucket storage class"
  default     = "STANDARD"
}
```
- Create a "terraform.tfvars" file and put there:
```terraform
service_account_key_file = "absolute/path/to/the/key"
cloud_id = "b1xxxxxxxxxxxxx"
folder_id = "b1xxxxxxxxxxxx"
```
- Files "main.tf", "variables.tf", "terraform.tfvars" should be in the same directory "terraform"

7. Now in the "terraform" directory put the following in the terminal:
```bash
terraform init
terraform plan
```
If you see all green rows, then put the following:
```bash
terraform apply
```
This command will create a resource in your cloud.
- Reload your console in Yandex Object Storage and you will see your new bucket "ny-taxi-bucket".
8. Now you can destroy your bucket by the following command:
```bash
terraform destroy
```
As you can see in your Yandex Console there is no more your "ny-taxi-bucket".

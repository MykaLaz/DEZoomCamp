# Homework 1

There is a homework of Module 1.

## Task 1. Understanding Docker images
*Run docker with the python:3.13 image. Use an entrypoint bash to interact with the container. What's the version of pip in the image?*

Answer:
I already have this container. So I use the following commands:
```bash
docker start python
docker exec python pip --version
```
I have pip version 25.3

## Task 2. Understanding Docker networking and docker-compose
*Given the following docker-compose.yaml, what is the hostname and port that pgadmin should use to connect to the postgres database? If multiple answers are correct, select any.*
```yaml
services:
  db:
    container_name: postgres
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: 'postgres'
      POSTGRES_PASSWORD: 'postgres'
      POSTGRES_DB: 'ny_taxi'
    ports:
      - '5433:5432'
    volumes:
      - vol-pgdata:/var/lib/postgresql/data

  pgadmin:
    container_name: pgadmin
    image: dpage/pgadmin4:latest
    environment:
      PGADMIN_DEFAULT_EMAIL: "pgadmin@pgadmin.com"
      PGADMIN_DEFAULT_PASSWORD: "pgadmin"
    ports:
      - "8080:80"
    volumes:
      - vol-pgadmin_data:/var/lib/pgadmin

volumes:
  vol-pgdata:
    name: vol-pgdata
  vol-pgadmin_data:
    name: vol-pgadmin_data
```

Answer:
- The hostname should be "postgres" as "container_name" of the service "db".
- The port should be 5432 as a port of the postgres container.

## Loading data to databse
- Go to the Homework directory
- Put the following code:
  ```bash
  uv run python pipeline.py
  ```

## Task 3. Counting short trips
*For the trips in November 2025 (lpep_pickup_datetime between '2025-11-01' and '2025-12-01', exclusive of the upper bound), how many trips had a trip_distance of less than or equal to 1 mile?*

Answer:
```sql
SELECT COUNT(1)
  FROM green_trips
 WHERE (
 	lpep_pickup_datetime::date >= '2025-11-01'
   AND lpep_pickup_datetime::date < '2025-12-01'
   )
   AND trip_distance <= 1;
```
8007

## Task 4. Longest trip for each day
*Which was the pick up day with the longest trip distance? Only consider trips with trip_distance less than 100 miles (to exclude data errors).*

Answer:
```sql
SELECT lpep_pickup_datetime::date
     , trip_distance
  FROM green_trips
 WHERE trip_distance = (SELECT MAX(trip_distance) AS max_trip_distance
   						       FROM green_trips
                         WHERE trip_distance < 100
                        );
```
2025-11-14

## Task 5. Biggest pickup zone
*Which was the pickup zone with the largest total_amount (sum of all trips) on November 18th, 2025?*

Answer:
```sql
  SELECT SUM(gt.total_amount) AS total_amount_sum
       , zones."Zone"
    FROM green_trips AS gt
    JOIN zones 
      ON gt."PULocationID" = zones."LocationID"
   WHERE lpep_pickup_datetime::date = '2025-11-18'
GROUP BY zones."Zone"
ORDER BY total_amount DESC
   LIMIT 1;
```
East Harlem North

## Task 6. Largest tip
*For the passengers picked up in the zone named "East Harlem North" in November 2025, which was the drop off zone that had the largest tip?*

Answer:
```sql
WITH pickup_trips AS (
	SELECT gt."PULocationID"
		 , zones."LocationID"
		 , zones."Zone"
		 , gt."DOLocationID"
		 , gt.tip_amount
  	  FROM green_trips AS gt
  	  JOIN zones
    	  ON gt."PULocationID" = zones."LocationID"
 	   WHERE zones."Zone" = 'East Harlem North'
)

SELECT zones."Zone"
	 , pt.tip_amount
  FROM pickup_trips AS pt
  JOIN zones
    ON pt."DOLocationID" = zones."LocationID"
 WHERE tip_amount = (SELECT MAX(tip_amount)
 					       FROM pickup_trips
                     );
```
or
```sql
   SELECT gt."PULocationID"
	      , pz."LocationID"
	      , pz."Zone"
	      , gt."DOLocationID"
	      , dz."LocationID"
	      , dz."Zone"
	      , gt.tip_amount
    FROM green_trips gt
    JOIN zones pz ON gt."PULocationID" = pz."LocationID"
    JOIN zones dz ON gt."DOLocationID" = dz."LocationID"
   WHERE pz."Zone" = 'East Harlem North'
ORDER BY gt.tip_amount DESC
   LIMIT 1;
 ```
Yorkville West

## Task 7. Terraform Workflow
*Which of the following sequences, respectively, describes the workflow for:*\
*1. Downloading the provider plugins and setting up backend*\
*2. Generating proposed changes and auto-executing the plan*\
*3. Remove all resources managed by terraform*

Answer:
```bash
terraform init
terraform apply -auto-approve
terraform destroy
```

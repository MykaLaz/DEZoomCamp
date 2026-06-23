# Import packages
import os.path
import urllib.error
import urllib.request

import pandas as pd
import pyarrow.parquet as pq
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# Loading data to local machine
urls = (
    "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-11.parquet",
    "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv",
)
dataset = "green_tripdata_2025-11.parquet"
if os.path.exists(f"./{dataset}"):
    print(f"Parquet file {dataset} is already downloaded!")
else:
    try:
        print("Donwloading parquet file...")
        urllib.request.urlretrieve(urls[0], dataset)
        print(f"{dataset} downloaded successfully!")
    except urllib.error.URLError as e:
        print(f"Download error: {e}")


# Loading data to the database
pg_user = "root"
pg_pass = "root"
pg_host = "localhost"
pg_port = 5433
pg_db = "ny_taxi"
pg_table = (
    "green_trips",
    "zones",
)

engine = create_engine(f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}")
chunksize = 100_000


def run():
    # Loading green taxi dataset
    first_chunk = True
    pq_green_taxi = pq.ParquetFile(f"./{dataset}")
    total_rows = pq_green_taxi.metadata.num_rows
    pq_iter_green_taxi = pq_green_taxi.iter_batches(batch_size=chunksize)
    with tqdm(
        total=total_rows, desc="Loading green_taxi_dataset in db", unit="row(s)"
    ) as pbar:
        for chunk in pq_iter_green_taxi:
            df_iter_green_taxi = chunk.to_pandas()
            if first_chunk:
                green_taxi_header = df_iter_green_taxi.head(0)
                green_taxi_header.to_sql(pg_table[0], con=engine, if_exists="replace")
                first_chunk = False
            df_iter_green_taxi.to_sql(
                pg_table[0], con=engine, if_exists="append", method="multi"
            )
            pbar.update(len(df_iter_green_taxi))

    # Load zones dataset
    first_chunk = True
    df_iter_zones = pd.read_csv(urls[1], iterator=True, chunksize=chunksize)
    for chunk in tqdm(df_iter_zones, desc="Loading zones in db"):
        if first_chunk:
            zones_header = chunk.head(0)
            zones_header.to_sql(
                pg_table[1], con=engine, if_exists="replace", method="multi"
            )
            first_chunk = False
        chunk.to_sql(pg_table[1], con=engine, if_exists="append")


if __name__ == "__main__":
    run()

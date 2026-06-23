import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm


# parameters
pg_user = 'root'
pg_pass = 'root'
pg_host = 'localhost'
pg_port = 5433
pg_db = 'ny_taxi'
pg_table = 'yellow_taxi_data'

year = 2015
month = 1

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}
parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]
chunksize = 100_000


# flow
def run():
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    dataset_path = f'/Users/marinalazareva/Documents/Data Engineering/DEZoomCamp/Module 1/yellow_tripdata_{year}-0{month}.csv'

    df_iter = pd.read_csv(dataset_path,
                          dtype=dtype,
                          parse_dates=parse_dates,
                          iterator=True,
                          chunksize=chunksize
                          )
    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            header = df_chunk.head(0)
            header.to_sql(name=pg_table,
                          con=engine,
                          if_exists='replace'
                          )
            first = False
        df_chunk.to_sql(name=pg_table,
                        con=engine,
                        if_exists='append'
                        )

if __name__ == '__main__':
    run()








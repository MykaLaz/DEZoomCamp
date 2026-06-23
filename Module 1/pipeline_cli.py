import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import click
from pathlib import Path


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


@click.command()
@click.argument('year', type=int)
@click.argument('month', type=int)
@click.argument('file_path', type=click.Path(exists=True, dir_okay=False, readable=True))

# Options - опциональные параметры с дефолтами
@click.option('--db-user', default='root', show_default=True, help='Database username')
@click.option('--db-pass', default='root', show_default=True, help='Database password', hide_input=False)
@click.option('--db-host', default='localhost', show_default=True, help='Database host')
@click.option('--db-port', default=5433, show_default=True, type=int, help='Database port')
@click.option('--db-name', default='ny_taxi', show_default=True, help='Database name')
@click.option('--table-name', default='yellow_taxi_data', show_default=True, help='Table name')
@click.option('--chunksize', default=100_000, show_default=True, type=int, help='Rows per chunk')
def run(year, month, file_path, db_user, db_pass, db_host, db_port,
        db_name, table_name, chunksize):
    """
    Load NYC Taxi data from CSV to PostgreSQL database.

    Arguments:
        YEAR: Year of the data (e.g., 2015)
        MONTH: Month of the data (e.g., 1 or 01)
        FILE_PATH: Path to the CSV file

    Examples:
        python pipeline_cli.py 2015 1 /path/to/yellow_tripdata_2015-01.csv

        python pipeline_cli.py 2020 12 data.csv --db-user admin --db-pass secret

        python pipeline_cli.py 2015 6 /custom/path.csv --chunksize 50000 --table-name trips
    """

    # Format month with leading zero for display
    month_formatted = f"{month:02d}"

    click.echo(f"Loading data from: {file_path}")
    click.echo(f"Year: {year}, Month: {month_formatted}")
    click.echo(f"Target: {db_name}@{db_host}:{db_port} -> {table_name}")
    click.echo(f"Chunk size: {chunksize:,} rows")
    click.echo("-" * 50)

    try:
        # Build connection string
        engine = create_engine(
            f'postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}'
        )

        # Test connection
        with engine.connect() as conn:
            click.echo(click.style("✓ Database connection successful", fg="green"))

        # Read CSV in chunks
        df_iter = pd.read_csv(file_path,
                              dtype=dtype,
                              parse_dates=parse_dates,
                              iterator=True,
                              chunksize=chunksize
                              )

        first = True
        chunk_count = 0

        with tqdm(desc="Processing chunks", unit="chunk") as pbar:
            for df_chunk in df_iter:
                if first:
                    # Create table with schema from first chunk (empty)
                    df_chunk.head(0).to_sql(name=table_name,
                                            con=engine,
                                            if_exists='replace',
                                            index=False
                                            )
                    click.echo(f"✓ Table '{table_name}' created")
                    first = False

                # Append data
                df_chunk.to_sql(name=table_name,
                                con=engine,
                                if_exists='append',
                                index=False
                                )
                chunk_count += 1
                pbar.update(1)
                pbar.set_postfix({"rows": f"{chunk_count * chunksize:,}"})

        click.echo(click.style(f"\n✓ Data loaded successfully! Total chunks: {chunk_count}", fg="green"))

    except FileNotFoundError:
        click.echo(click.style(f"✗ File not found: {file_path}", fg="red"), err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"), err=True)
        raise click.Abort()


if __name__ == '__main__':
    run()
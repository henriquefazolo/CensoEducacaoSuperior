import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
# Replace with the correct path to your models
from sql_utils.models.region import Region
from sql_utils.models.base import Base

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_regions(folder_path, name_filter):
    """
    Reads all CSVs in a folder and populates the regions table with unique values.
    """
    # Create the table if it doesn't exist
    Base.metadata.create_all(bind=engine)

    # Recursive search for files
    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)
    session = SessionLocal()

    print(f"Starting Region population from {len(files)} files...")

    try:
        for file_path in files:
            print(f"Checking regions in: {os.path.basename(file_path)}")

            # Read only the unique pairs of Region Code and Name
            # We use drop_duplicates() to avoid processing the same region millions of times per file
            df_regions = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_REGIAO', 'NO_REGIAO'],
                low_memory=False
            ).dropna().drop_duplicates()

            for _, row in df_regions.iterrows():
                region_id = int(row['CO_REGIAO'])
                region_name = str(row['NO_REGIAO'])

                # Check if this region is already in the database
                statement = select(Region).where(Region.id == region_id)
                existing_region = session.execute(statement).scalar_one_or_none()

                if not existing_region:
                    print(f"New region found: {region_name} (ID: {region_id}). Adding...")
                    new_region = Region(id=region_id, name=region_name)
                    session.add(new_region)
                    # Commit per region to ensure availability for next steps
                    session.commit()

        print("Region population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    # Ensure this path is correct for your environment
    PATH_TO_CSVS = r'/microdados'
    # Regions can be extracted from CURSO or IES files as they share geographic metadata
    populate_regions(PATH_TO_CSVS, name_filter='CURSO')
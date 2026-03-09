import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sql_utils.models.base import Base
from sql_utils.models.cine_general_area import CineGeneralArea

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_cine_general_areas(folder_path, name_filter):
    """
    Reads all CSVs in a folder and populates the cine_general_areas table with unique values.
    """
    # Create the table if it doesn't exist
    Base.metadata.create_all(bind=engine)

    # Recursive search for files
    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)
    session = SessionLocal()

    print(f"Starting CineGeneralArea population from {len(files)} files...")

    try:
        for file_path in files:
            print(f"Checking CineGeneralArea in: {os.path.basename(file_path)}")

            # Read only the unique pairs of Region Code and Name
            # We use drop_duplicates() to avoid processing the same region millions of times per file
            df = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_CINE_AREA_GERAL', 'NO_CINE_AREA_GERAL'],
                dtype={'CO_CINE_AREA_GERAL': str},
                low_memory=False
            ).dropna().drop_duplicates()

            for _, row in df.iterrows():
                id = int(row['CO_CINE_AREA_GERAL'])
                name = str(row['NO_CINE_AREA_GERAL'])

                # Check if this region is already in the database
                statement = select(CineGeneralArea).where(CineGeneralArea.id == id)
                existing = session.execute(statement).scalar_one_or_none()

                if not existing:
                    print(f"New found: {name} (ID: {id}). Adding...")
                    new = CineGeneralArea(id=id, name=name)
                    session.add(new)
                    # Commit per region to ensure availability for next steps
                    session.commit()

        print("CineGeneralArea population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    # Ensure this path is correct for your environment
    PATH_TO_CSVS = r'/microdados'
    # Regions can be extracted from CURSO or IES files as they share geographic metadata
    populate_cine_general_areas(PATH_TO_CSVS, name_filter='CURSO')
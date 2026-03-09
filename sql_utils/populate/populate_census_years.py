import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sql_utils.models.census_year import CensusYear
from sqlalchemy import select
import glob


# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_census_years(folder_path, name_filter):
    """
    Reads all CSVs in a folder and populates the census_years table.
    """
    # Create the table if it doesn't exist
    CensusYear.__table__.create(bind=engine, checkfirst=True)

    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)
    session = SessionLocal()

    print(f"Starting CensusYear population from {len(files)} files...")

    try:
        for file_name in files:
            file_path = os.path.join(folder_path, file_name)

            # Read only the first row and the specific column to be fast
            # INEP files are huge, so we don't load the whole file here
            df_sample = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                nrows=1,
                usecols=['NU_ANO_CENSO']
            )

            year_value = int(df_sample['NU_ANO_CENSO'].iloc[0])

            # Check if this year is already in the database
            statement = select(CensusYear).where(CensusYear.year == year_value)

            # 2. We execute and get the first result
            existing_year = session.execute(statement).scalar_one_or_none()

            if not existing_year:
                print(f"New year found: {year_value}. Adding to database...")
                new_year = CensusYear(year=year_value)
                session.add(new_year)
                # Commit immediately to ensure the next file sees it
                session.commit()
            else:
                print(f"Year {year_value} already exists. Skipping...")

        print("CensusYear population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    PATH_TO_CSVS = r'/microdados'
    populate_census_years(PATH_TO_CSVS, name_filter=r'CURSO')
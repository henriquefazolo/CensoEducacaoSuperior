import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
# Certifique-se de que o import aponte para onde sua classe State e Base estão definidas
from sql_utils.models.state import State
from sql_utils.models.base import Base

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_states(folder_path, name_filter):
    """
    Reads CSVs and populates the states table with unique records.
    Ensures data types are consistent to avoid DtypeWarnings.
    """
    # Create the table if it doesn't exist
    Base.metadata.create_all(bind=engine)

    # Recursive search for files containing the filter (e.g., 'CURSO')
    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)
    session = SessionLocal()

    print(f"Starting State population from {len(files)} files...")

    try:
        for file_path in files:
            print(f"Extracting states from: {os.path.basename(file_path)}")

            # Reading specific columns and enforcing string types to prevent DtypeWarning
            # We use CO_REGIAO to maintain the Foreign Key relationship
            df_states = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_UF', 'SG_UF', 'NO_UF', 'CO_REGIAO'],
                dtype={
                    'CO_UF': str,
                    'SG_UF': str,
                    'NO_UF': str,
                    'CO_REGIAO': str
                }
            ).dropna().drop_duplicates()

            for _, row in df_states.iterrows():
                state_id = int(row['CO_UF'])

                # Check if this state is already in the database
                statement = select(State).where(State.id == state_id)
                existing_state = session.execute(statement).scalar_one_or_none()

                if not existing_state:
                    print(f"New state found: {row['SG_UF']} - {row['NO_UF']}. Adding...")
                    new_state = State(
                        id=state_id,
                        initials=str(row['SG_UF']),
                        name=str(row['NO_UF']),
                        region_id=int(row['CO_REGIAO'])
                    )
                    session.add(new_state)
                    # Commit per record to ensure data integrity during the loop
                    session.commit()

        print("State population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred during population: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    # Ajuste o caminho para a sua pasta de microdados
    PATH_TO_CSVS = r'/microdados'
    populate_states(PATH_TO_CSVS, name_filter='CURSO')
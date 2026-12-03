
import pandas as pd
from pathlib import Path

# Chemin principal du projet
BASE_DIR = Path(__file__).resolve().parent.parent


# =====================================
# EXTRACT : Lecture des données brutes
# =====================================

def extract_data():

    file_path = BASE_DIR / "data" / "raw" / "call-center-1000 (1).csv"

    df = pd.read_csv(file_path)

    print("Données extraites avec succès !")
    print("Nombre de lignes :", len(df))

    return df


# =====================================
# TRANSFORM : Nettoyage et préparation
# =====================================

def transform_data(df):

    df = df.copy()

    # Conversion de la date
    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    # Conversion de l'heure
    df["time"] = pd.to_datetime(
        df["time"], format="%H:%M", errors="coerce"
    ).dt.time

    # Suppression des identifiants dupliqués
    df = df.drop_duplicates(subset=["call_id"])

    # Création des colonnes temporelles
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Conversion des secondes en minutes
    df["wait_minutes"] = df["wait_seconds"] / 60
    df["handle_minutes"] = df["handle_seconds"] / 60

    print("Transformation terminée !")

    return df


# =====================================
# LOAD : Sauvegarde des données
# =====================================

def load_data(df):

    output_path = BASE_DIR / "data" / "cleaned" / "call_center_cleaned.csv"

    # Création du dossier si nécessaire
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print("Données chargées avec succès !")
    print("Fichier sauvegardé :", output_path)


# =====================================
# ETL PIPELINE : Exécution complète
# =====================================

def run_etl():

    df = extract_data()

    df = transform_data(df)

    load_data(df)

    print("\nETL Pipeline exécuté avec succès !")


# Exécution du programme
if __name__ == "__main__":
    run_etl()

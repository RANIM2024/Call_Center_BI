
import psycopg2
from getpass import getpass


def connect_db():

    try:
        conn = psycopg2.connect(
            host="localhost",
            database="Call_Center_DW",
            user="postgres",
            password=getpass("Entrez le mot de passe PostgreSQL : "),
            port="5432"
        )

        print("Connexion à PostgreSQL réussie !")

        return conn

    except Exception as e:
        print("Erreur de connexion :", e)
        return None


if __name__ == "__main__":
    conn = connect_db()

    if conn:
        conn.close()
        print("Connexion fermée.")

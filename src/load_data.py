
import pandas as pd
from pathlib import Path
from database import connect_db

# Chemin du fichier nettoyé
BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "data" / "cleaned" / "call_center_cleaned.csv"


def load_data():

    # Lecture du fichier CSV
    df = pd.read_csv(file_path, parse_dates=["date"])

    print("Fichier CSV chargé :", len(df), "appels")

    # Connexion à PostgreSQL
    conn = connect_db()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        # =================================
        # 1. Chargement de dim_date
        # =================================

        for d in df["date"].dropna().unique():
            date_value = pd.Timestamp(d).date()

            cursor.execute("""
                INSERT INTO dim_date (call_date, year, month, day)
                SELECT %s, %s, %s, %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM dim_date WHERE call_date = %s
                )
            """, (
                date_value,
                date_value.year,
                date_value.month,
                date_value.day,
                date_value
            ))

        # Récupération des identifiants des dates
        cursor.execute("SELECT date_id, call_date FROM dim_date")
        date_map = {d: i for i, d in cursor.fetchall()}

        # =================================
        # 2. Chargement de dim_agent
        # =================================

        for agent in df["agent"].dropna().unique():
            cursor.execute("""
                INSERT INTO dim_agent (agent_name)
                SELECT %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM dim_agent WHERE agent_name = %s
                )
            """, (agent, agent))

        cursor.execute("SELECT agent_id, agent_name FROM dim_agent")
        agent_map = {name: i for i, name in cursor.fetchall()}

        # =================================
        # 3. Chargement de dim_queue
        # =================================

        for queue in df["queue"].dropna().unique():
            cursor.execute("""
                INSERT INTO dim_queue (queue_name)
                SELECT %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM dim_queue WHERE queue_name = %s
                )
            """, (queue, queue))

        cursor.execute("SELECT queue_id, queue_name FROM dim_queue")
        queue_map = {name: i for i, name in cursor.fetchall()}

        # =================================
        # 4. Chargement de dim_reason
        # =================================

        for reason in df["reason"].dropna().unique():
            cursor.execute("""
                INSERT INTO dim_reason (reason_name)
                SELECT %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM dim_reason WHERE reason_name = %s
                )
            """, (reason, reason))

        cursor.execute("SELECT reason_id, reason_name FROM dim_reason")
        reason_map = {name: i for i, name in cursor.fetchall()}

        # =================================
        # 5. Chargement de fact_calls
        # =================================

        for row in df.itertuples(index=False):

            date_value = pd.Timestamp(row.date).date()

            satisfaction = (
                None if pd.isna(row.satisfaction)
                else int(row.satisfaction)
            )

            cursor.execute("""
                INSERT INTO fact_calls (
                    call_id, date_id, agent_id, queue_id,
                    reason_id, wait_seconds, handle_seconds,
                    resolved, satisfaction
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (call_id) DO NOTHING
            """, (
                row.call_id,
                date_map[date_value],
                agent_map[row.agent],
                queue_map[row.queue],
                reason_map[row.reason],
                int(row.wait_seconds),
                int(row.handle_seconds),
                bool(row.resolved),
                satisfaction
            ))

        conn.commit()

        print("Chargement terminé avec succès !")
        print("Nombre d'appels traités :", len(df))

        cursor.close()

    except Exception as e:
        conn.rollback()
        print("Erreur lors du chargement :", e)

    finally:
        conn.close()


if __name__ == "__main__":
    load_data()

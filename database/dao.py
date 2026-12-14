from database.DB_connect import DBConnect
from model.magazzino import Magazzino

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_magazzini():
        cnx = DBConnect.get_connection()
        result = []

        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ SELECT * FROM magazzino """
        try:
            cursor.execute(query)
            for row in cursor:
                result.append(Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=bool(row["attivo"])
                ))
        except Exception as e:
            print(f"Errore durante la query get_magazzini: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_rotte_fino_anno(anno):
        cnx = DBConnect.get_connection()
        result = []

        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
                    FROM rotta
                    WHERE anno <= %s """
        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                result.append({
                    "id_magazzino1": row["id_magazzino1"],
                    "id_magazzino2": row["id_magazzino2"],
                    "distanza": float(row["distanza"]),
                    "tipo_strada": row["tipo_strada"]
                })
        except Exception as e:
            print(f"Errore durante la query get_rotte_fino_anno: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

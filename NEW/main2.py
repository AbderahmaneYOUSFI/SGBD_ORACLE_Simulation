from minisgbd import MiniSGBD

def main2():
    print("=== SOUTENANCE MINI-SGBD ===\n")

    db = MiniSGBD("etudiants.db")

    # ---------------------------------------------------------
    # ÉTAPE 1 : REMPLISSAGE (Buffer & Disque)
    # ---------------------------------------------------------
    print("=== ÉTAPE 1 : REMPLISSAGE (Buffer & Disque) ===")

    db.insertRecord("Record_A")   # ID 0
    db.insertRecord("Record_B")
       # ID 1

    print("Lecture immédiate Record_A :", db.readRecord(0))
    print()

    # ---------------------------------------------------------
    # ÉTAPE 2 : ANNULATION (Atomicité & TIV)
    # ---------------------------------------------------------
    print("=== ÉTAPE 2 : ANNULATION (Atomicité & TIV) ===")

    db.tx.begin()
    db.updateRecord(0, "Record_A_MODIFIE")
    db.tx.rollback()

    print("Après rollback, Record_A :", db.readRecord(0))
    print()

    # ---------------------------------------------------------
    # ÉTAPE 3 : PERSISTENCE (Commit & Journal)
    # ---------------------------------------------------------
    print("=== ÉTAPE 3 : PERSISTENCE (Commit & Journal) ===")

    db.tx.begin()
    db.updateRecord(1, "Record_B_FINAL")
    db.tx.commit()

    print("Record_B après commit :", db.readRecord(1))
    print("Vérifiez la taille du journal (log) dans le dossier.")
    print()

    # ---------------------------------------------------------
    # ÉTAPE 4 : PRÉPARATION AU CRASH
    # ---------------------------------------------------------
    print("=== ÉTAPE 4 : PRÉPARATION AU CRASH ===")

    db.tx.begin()
    db.insertRecord("Record_C_FANTOME")   # ID 2
    print("Record_C_FANTOME inséré mais transaction NON validée.")
    print()

    # ---------------------------------------------------------
    # ÉTAPE 5 : CRASH & RECOVERY
    # ---------------------------------------------------------
    print("=== ÉTAPE 5 : CRASH & RECOVERY ===")

    print(">>> SIMULATION CRASH <<<")
    db.simulateCrash()

    print(">>> RECOVERY <<<")
    db.recover()

    print("\n=== ÉTAT FINAL DE LA BASE ===")
    for i in range(10):
        rec = db.readRecord(i)
        if rec:
            print(f"Record {i} :", rec)
if __name__ == "__main__":
    main2()
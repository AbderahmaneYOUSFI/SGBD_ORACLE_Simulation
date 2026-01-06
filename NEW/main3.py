from minisgbd import MiniSGBD

def main3():
    print("=== SOUTENANCE MINI-SGBD ===\n")

    # ---------------------------------------------------------
    # ÉTAT INITIAL : Base vide
    # ---------------------------------------------------------
    db = MiniSGBD("etudiants.db")

    # ---------------------------------------------------------
    # ÉTAPE 1 : REMPLISSAGE (Buffer & Disque)
    # ---------------------------------------------------------
    print("=== ÉTAPE 1 : REMPLISSAGE (Buffer & Disque) ===")

    db.insertRecord("Record_A")   # ID 0
    db.insertRecord("Record_B")   # ID 1

    print("Lecture immédiate Record_A :", db.readRecord(0))
    print()

    # ---------------------------------------------------------
    # ÉTAPE 2 : ANNULATION (Atomicité & TIV)
    # ---------------------------------------------------------
    print("=== ÉTAPE 2 : ANNULATION (Atomicité & TIV) ===")

    db.begin()
    db.updateRecord(0, "Record_A_MODIFIE")
    db.rollback()

    print("Après rollback, Record_A :", db.readRecord(0))
    print()

    # ---------------------------------------------------------
    # ÉTAPE 3 : PERSISTENCE (Commit & Journal)
    # ---------------------------------------------------------
    print("=== ÉTAPE 3 : PERSISTENCE (Commit & Journal) ===")

    db.begin()
    db.updateRecord(1, "Record_B_FINAL")
    db.commit()

    print("Record_B après commit :", db.readRecord(1))
    print("Vérifiez la présence/taille du fichier log.txt")
    print()

    # ---------------------------------------------------------
    # ÉTAPE 4 : PRÉPARATION AU CRASH
    # ---------------------------------------------------------
    print("=== ÉTAPE 4 : PRÉPARATION AU CRASH ===")

    db.begin()
    db.insertRecord("Record_C_FANTOME")   # ID 2
    print("Record_C_FANTOME inséré mais transaction NON validée.")
    print()
    print("Lecture avant crash de Record_C_FANTOME :", db.readRecord(2))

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
    main3()
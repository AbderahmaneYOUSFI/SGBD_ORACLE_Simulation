from minisgbd import MiniSGBD

def main():
    print("=== TEST MINI-SGBD ===")

    # création du SGBD
    db = MiniSGBD("etudiants.db")

    print("\n--- TD1 : INSERT + READ ---")
    db.insertRecord("Etudiant 1")
    db.insertRecord("Etudiant 2")
    db.insertRecord("Etudiant 3")

    print("Record 0 :", db.readRecord(0))
    print("Record 1 :", db.readRecord(1))
    print("Record 2 :", db.readRecord(2))
    
    print("\n--- TD2 : INSERT SYNC ---")
    db.insertRecordSync("Etudiant Sync 4")
    print("Record 3 :", db.readRecord(3))

    print("\n--- TD3 : TRANSACTIONS ---")
    db.begin()
    db.insertRecord("Etudiant 100")
    db.insertRecord("Etudiant 101")
    print("Avant rollback, record 4 :", db.readRecord(4))
    db.rollback()
    print("Après rollback, record 4 (doit être vide ou ancien) :", db.readRecord(4))

    db.begin()
    db.insertRecord("Etudiant 200")
    db.insertRecord("Etudiant 201")
    db.commit()
    print("Après commit, record 4 :", db.readRecord(4))
    print("Après commit, record 5 :", db.readRecord(5))

    print("\n--- TD4 : UPDATE + VERROUS + TIV ---")
    db.begin()
    db.updateRecord(0, "Etudiant 1 MODIFIE")
    print("Lecture record 0 pendant transaction :", db.readRecord(0))
    db.rollback()
    print("Lecture record 0 après rollback :", db.readRecord(0))

    print("\n--- TD5 : CHECKPOINT + CRASH + RECOVER ---")
    db.begin()
    db.updateRecord(1, "Etudiant 2 MODIFIE")
    db.commit()

    print("Avant crash, record 1 :", db.readRecord(1))

    print("\n>>> SIMULATION CRASH <<<")
    db.crash()

    print("\n>>> RECOVERY <<<")
    db.recover()

    print("Après recovery, record 1 :", db.readRecord(1))


if __name__ == "__main__":
    main()
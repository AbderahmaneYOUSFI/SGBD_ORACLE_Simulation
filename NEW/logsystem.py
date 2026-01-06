class LogType:
    BEGIN = "BEGIN"
    UPDATE = "UPDATE"
    INSERT = "INSERT"
    COMMIT = "COMMIT"
    ROLLBACK = "ROLLBACK"
    CHECKPOINT = "CHECKPOINT"


class LogEntry:
    def __init__(self, tx, rid, before, after, type):
        self.tx = tx # identifiant de la transaction
        self.rid = rid # RecordId de l'enregistrement modifié
        self.before = before # état avant modification
        self.after = after # état après modification
        self.type = type # type de l'entrée de log


class LogManager:
    def __init__(self, filename="log.txt"):
        self.filename = filename # fichier de log
        self.log = [] # liste des LogEntry

    def append(self, entry): # ajoute une entrée de log
        self.log.append(entry)

    def flush(self): # écrit les entrées de log dans le fichier de log
        with open(self.filename, "a") as f: # ouvrir en mode ajout
            for e in self.log:
                rid = e.rid.serialize() if e.rid else "None"
                before = e.before if e.before else "None"
                after = e.after if e.after else "None"

                f.write(f"{e.type}|{e.tx}|{rid}|{before}|{after}\n")

        self.log.clear() 
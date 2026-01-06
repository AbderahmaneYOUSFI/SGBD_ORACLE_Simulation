from storage import *
from buffer import BufferManager
from tiv import TIVBuffer
from locking import LockManager, RecordId
from logsystem import LogManager, LogEntry, LogType
from transaction import TransactionManager

PAGE_SIZE = 4096
RECORD_SIZE = 100
RECORDS_PER_PAGE = PAGE_SIZE // RECORD_SIZE


class MiniSGBD:
    # Le SGBD principal : regroupe disque, buffer, transactions, verrous, journal
    def __init__(self, filename):
        self.disk = DiskManager(filename) # gestion du disque
        self.buffer = BufferManager(self.disk)  # gestion du buffer
        self.tiv = TIVBuffer() # gestion du TIV
        self.locks = LockManager() # gestion des verrous
        self.log = LogManager() # gestion du journal
        self.tx = TransactionManager(self.buffer, self.tiv, self.locks, self.log) # gestion des transactions

    
    #   TD1 : INSERT + READ
    

    def insertRecord(self, text):
        record = encode_record(text) # encoder en bytes
        page_count = self.disk.get_page_count() # nombre de pages sur le disque

        if page_count == 0: # pas de page → en créer une
            page = self.disk.append_empty_page()
            page_id = page.page_id
        else:
            page_id = page_count - 1

        frame = self.buffer.fix_page(page_id) # FIX pour travailler sur la vraie page du buffer
        page = frame.page

        # si transaction en cours → sauver l'image avant de la page dans le TIV
        if self.tx.in_tx:
            # on ne sauvegarde qu'une fois par page
            if page_id not in self.tiv.before:
                self.tiv.save_before(page)
            frame.transactional = True

        # chercher un slot libre
        slot = None
        for s in range(RECORDS_PER_PAGE):
            if page.get_record(s).strip(b'\x00') == b'':
                slot = s
                break

        if slot is None:
            # page pleine → nouvelle page
            self.buffer.unfix_page(page_id)
            page = self.disk.append_empty_page()
            page_id = page.page_id
            frame = self.buffer.fix_page(page_id)
            page = frame.page
            slot = 0

            if self.tx.in_tx: # transaction en cours → sauver l'image avant
                if page_id not in self.tiv.before: 
                    self.tiv.save_before(page)
                frame.transactional = True

        # écrire dans le TIA (buffer)
        page.set_record(slot, record)
        frame.dirty = True

        # hors transaction → on force sur disque
        if not self.tx.in_tx:
            self.disk.write_page(page)
            frame.dirty = False

        self.buffer.unfix_page(page_id) 

    
    def readRecord(self, record_id):
        # lecture simple : calcule page + slot
        page_id = record_id // RECORDS_PER_PAGE
        slot = record_id % RECORDS_PER_PAGE

        # FIX la page
        frame = self.buffer.fix_page(page_id)

        data = frame.page.get_record(slot) # lire l'enregistrement
        self.buffer.unfix_page(page_id) # UNFIX

        return decode_record(data) # décoder en str

    
    #   TD2 : INSERT SYNC
    

    def insertRecordSync(self, text):
        record = encode_record(text) # encoder en bytes
        page_count = self.disk.get_page_count() # nombre de pages sur le disque

        if page_count == 0:
            page = self.disk.append_empty_page() # pas de page → en créer une
            page_id = page.page_id
        else:
            page_id = page_count - 1

        # FIX pour travailler sur la vraie page du buffer
        frame = self.buffer.fix_page(page_id)
        page = frame.page # obtenir la page

        # chercher un slot libre
        slot = None
        for s in range(RECORDS_PER_PAGE): 
            if page.get_record(s).strip(b'\x00') == b'':
                slot = s
                break

        # si page pleine → nouvelle page
        if slot is None:
            self.buffer.unfix_page(page_id)
            page = self.disk.append_empty_page()
            page_id = page.page_id
            frame = self.buffer.fix_page(page_id)
            slot = 0

        # écrire dans la page
        frame.page.set_record(slot, record)
        frame.dirty = True

        # écriture immédiate sur disque
        self.disk.write_page(frame.page)
        frame.dirty = False

        self.buffer.unfix_page(page_id)

    
    #   TD3 : TRANSACTIONS
    

    def begin(self):
        self.tx.begin()

    def commit(self):
        self.tx.commit()

    def rollback(self):
        self.tx.rollback()

    
    #   TD4 : UPDATE + VERROUS + TIV
    

    def updateRecord(self, record_id, new_text):
        page_id = record_id // RECORDS_PER_PAGE # calculer page
        slot = record_id % RECORDS_PER_PAGE # calculer slot
        rid = RecordId(page_id, slot) # créer RecordId

        # FIX la page
        frame = self.buffer.fix_page(page_id)

        # lire l'ancien enregistrement
        old_data = frame.page.get_record(slot)

        # si transaction → gérer verrous + TIV
        if self.tx.in_tx:
            # vérifier verrou
            if not self.locks.lock(rid):
                print("Erreur : enregistrement déjà verrouillé")
                self.buffer.unfix_page(page_id)
                return

            # sauvegarder image avant
            self.tiv.save_before(frame.page)

            # log UPDATE (before)
            self.log.append(LogEntry(self.tx.tx_id, rid, old_data, None, LogType.UPDATE))

        # écrire la nouvelle valeur dans TIA
        new_data = encode_record(new_text)
        frame.page.set_record(slot, new_data)
        frame.dirty = True

        # si transaction → log after
        if self.tx.in_tx:
            self.log.append(LogEntry(self.tx.tx_id, rid, None, new_data, LogType.UPDATE))

        # UNFIX
        self.buffer.unfix_page(page_id)

    # ============================
    #   TD5 : CRASH + RECOVER
    # ============================
    def simulateCrash(self):
        print(">>> Crash simulé : buffer vidé")

        # On vide le buffer (TIA)
        self.buffer.frames.clear()

        # On vide le TIV
        if hasattr(self, "tiv"):
            self.tiv.before.clear()

        # On vide les verrous
        if hasattr(self, "locks"):
            self.locks.locks.clear()

        # On ne touche PAS au journal

    def recover(self):
        print(">>> RECOVERY : démarrage...")

        entries = []

        # 1) Lire le journal
        try:
            with open("log.txt", "r") as f: # ouvrir en mode lecture
                for line in f:
                    parts = line.strip().split("|")
                    
                    type_ = parts[0] # type de l'entrée
                    tx = parts[1] # id de la transaction
                    rid_str = parts[2] # RecordId sérialisé
                    before_str = parts[3] # état avant
                    after_str = parts[4] # état après

                    
                    rid = None
                    if rid_str != "None":
                        # rid_str = "(0,1)" → tuple
                        page_id, slot_id = eval(rid_str) 
                        rid = RecordId(page_id, slot_id) # reconstruire RecordId

                    before = None if before_str == "None" else eval(before_str)
                    after = None if after_str == "None" else eval(after_str)

                    entries.append(LogEntry(tx, rid, before, after, type_)) # reconstruire LogEntry
        except FileNotFoundError:
            print("Aucun journal trouvé, rien à récupérer.")
            return

        # 2) Identifier les transactions BEGIN / COMMIT
        begun = set() # transactions ayant commencé
        committed = set() # transactions ayant commit

        for e in entries: 
            if e.type == LogType.BEGIN:
                begun.add(e.tx) # transaction a commencé
            elif e.type == LogType.COMMIT:
                committed.add(e.tx) # transaction a commit

        uncommitted = begun - committed # transactions non commit

        # 3) REDO : rejouer les opérations des transactions commit
        print("Phase REDO")
        for e in entries:
            if e.tx in committed and e.type in (LogType.UPDATE, LogType.INSERT): # seules ces opérations
                if e.rid is None or e.after is None: # pas de données → ignorer
                    continue

                page_id = e.rid.page_id # page modifiée
                slot_id = e.rid.slot_id # slot modifié

                frame = self.buffer.fix_page(page_id) # FIX la page
                frame.page.set_record(slot_id, e.after) # appliquer l'état after
                frame.dirty = True # marquer comme modifiée
                self.disk.write_page(frame.page) # écrire sur disque
                self.buffer.unfix_page(page_id) # UNFIX

        # 4) UNDO : annuler les opérations des transactions non commit
        print("Phase UNDO")
        for e in reversed(entries):
            if e.tx in uncommitted and e.type in (LogType.UPDATE, LogType.INSERT):
                if e.rid is None:
                    continue

                page_id = e.rid.page_id
                slot_id = e.rid.slot_id

                frame = self.buffer.fix_page(page_id) # FIX la page

                if e.type == LogType.UPDATE: # On annule un UPDATE → restaurer before
                    if e.before is not None: # restaurer l'état avant
                        frame.page.set_record(slot_id, e.before)
                elif e.type == LogType.INSERT:
                    # On annule un INSERT → on efface le record
                    frame.page.set_record(slot_id, b"\x00" * len(frame.page.get_record(slot_id)))

                frame.dirty = True # marquer comme modifiée
                self.disk.write_page(frame.page) # écrire sur disque
                self.buffer.unfix_page(page_id) # UNFIX

        print("RECOVERY terminé.")
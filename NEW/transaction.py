from locking import RecordId
from logsystem import LogEntry, LogType

class TransactionManager:
    def __init__(self, buffer, tiv, locks, log):
        self.buffer = buffer # BufferManager
        self.tiv = tiv # TIVBuffer
        self.locks = locks # LockManager
        self.log = log # LogManager
        self.in_tx = False # indique si une transaction est en cours
        self.tx_id = 0 # identifiant de la transaction courante

    def begin(self):
        self.tx_id += 1 # nouveau id de transaction
        self.in_tx = True # une transaction est en cours
        self.log.append(LogEntry(self.tx_id, None, None, None, LogType.BEGIN)) # log début

    def commit(self):
        self.log.append(LogEntry(self.tx_id, None, None, None, LogType.COMMIT)) # log commit
        self.log.flush() # écrire le log
        self.tiv.clear() # vider le TIV
        self.locks.unlock_all() # libérer tous les verrous
        self.in_tx = False # plus de transaction en cours

    def rollback(self):
        # restaurer les images avant
        for page_id, old_page in self.tiv.before.items(): 
            frame = self.buffer.frames[page_id] 
            frame.page = old_page
            frame.dirty = False

        self.log.append(LogEntry(self.tx_id, None, None, None, LogType.ROLLBACK))
        self.log.flush()

        self.tiv.clear()
        self.locks.unlock_all()
        self.in_tx = False
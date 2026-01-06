class TransactionManager:
    def __init__(self):
        self.in_transaction = False
        self.transaction_record_count = 0
        self.transactional_pages = set()

    def begin(self, file_manager):
        file_size = file_manager.file_size()
        self.transaction_record_count = file_size // file_manager.RECORD_SIZE
        self.in_transaction = True
        self.transactional_pages = set()
        print("Transaction started")

    def commit(self, buffer_manager, file_manager):
        if not self.in_transaction:
            return

        for page_id in self.transactional_pages:
            if page_id in buffer_manager.dirty_pages:
                buffer_manager.FORCE(page_id, file_manager)

        self.transactional_pages = set()
        self.in_transaction = False
        print("Transaction committed")

    def rollback(self, buffer_manager):
        if not self.in_transaction:
            return

        for page_id in self.transactional_pages:
            if page_id in buffer_manager.buffer:
                del buffer_manager.buffer[page_id]
            if page_id in buffer_manager.dirty_pages:
                buffer_manager.dirty_pages.remove(page_id)

        self.transactional_pages = set()
        self.in_transaction = False
        print("Transaction rolled back")

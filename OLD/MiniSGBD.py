from OLD.file_manager import FileManager
from OLD.buffer_manager import BufferManager
from OLD.transaction_manager import TransactionManager

class MiniSGBD:
    def __init__(self, filename):
        self.file_manager = FileManager(filename)
        self.buffer = BufferManager()
        self.tx = TransactionManager()


    def insertRecord(self, data):
        data_bytes = data.encode('utf-8')
        if len(data_bytes) < 100:
            data_bytes += b'\x00' * (100 - len(data_bytes))
        else:
            data_bytes = data_bytes[:100]

        if self.tx.in_transaction:
            record_count = self.tx.transaction_record_count
            page_id = record_count // 40
            pos = (record_count % 40) * 100

            page = self.buffer.FIX(page_id, self.file_manager)
            page[pos:pos+100] = data_bytes
            self.buffer.USE(page_id)
            self.tx.transactional_pages.add(page_id)

            self.tx.transaction_record_count += 1

        else:
            self.file_manager.append_record_bytes(data_bytes)

    def readRecord(self, record_id):
        data = self.file_manager.read_record_bytes(record_id)
        return data.decode().rstrip('\x00')

    def FIX(self, page_id):
        return self.buffer.FIX(page_id, self.file_manager)

    def UNFIX(self, page_id):
        return self.buffer.UNFIX(page_id)

    def USE(self, page_id):
        return self.buffer.USE(page_id)

    def FORCE(self, page_id):
        return self.buffer.FORCE(page_id, self.file_manager)

    def begin(self):
        self.tx.begin(self.file_manager)

    def commit(self):
        self.tx.commit(self.buffer, self.file_manager)

    def rollback(self):
        self.tx.rollback(self.buffer)

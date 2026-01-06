class BufferManager:
    def __init__(self):
        self.buffer = {}
        self.dirty_pages = set()

    def FIX(self, page_id, file_manager):
        if page_id not in self.buffer:
            data = file_manager.read_page_bytes(page_id)
            self.buffer[page_id] = bytearray(data)
        return self.buffer[page_id]

    def UNFIX(self, page_id):
        print("UNFIX called for page:", page_id)

    def USE(self, page_id):
        if page_id in self.buffer:
            self.dirty_pages.add(page_id)

    def FORCE(self, page_id, file_manager):
        if page_id not in self.buffer:
            return

        file_manager.write_page_bytes(page_id, self.buffer[page_id])
        self.dirty_pages.remove(page_id)

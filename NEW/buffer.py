from storage import DiskManager

class BufferFrame:
    def __init__(self, page):
        self.page = page # instance de Page
        self.pin = 0 # nombre de FIX en cours
        self.dirty = False  # modifiée depuis le disque
        self.transactional = False # modifiée dans une transaction


class BufferManager:
    def __init__(self, disk_manager):
        self.disk = disk_manager # instance de DiskManager
        self.frames = {}  # page_id → BufferFrame

    def fix_page(self, page_id):
        # charge la page si pas en mémoire
        if page_id not in self.frames:
            page = self.disk.read_page(page_id)
            self.frames[page_id] = BufferFrame(page)
        frame = self.frames[page_id]
        frame.pin += 1
        return frame

    def unfix_page(self, page_id):
        frame = self.frames[page_id]
        frame.pin -= 1

    def use_page(self, page_id):
        self.frames[page_id].dirty = True

    def force_page(self, page_id):
        frame = self.frames[page_id] # obtenir le BufferFrame
        if frame.dirty: # si modifiée, écrire sur le disque
            self.disk.write_page(frame.page)
            frame.dirty = False
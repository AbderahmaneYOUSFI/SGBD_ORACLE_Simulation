from config import PAGE_SIZE, RECORD_SIZE, RECORDS_PER_PAGE

class Page:
    # Une page contient 4096 octets
    def __init__(self, page_id):
        self.page_id = page_id
        self.data = bytearray(PAGE_SIZE)

    # lire un enregistrement dans la page
    def get_record(self, slot): # slot = numéro de l'enregistrement
        start = slot * RECORD_SIZE
        end = start + RECORD_SIZE
        return bytes(self.data[start:end])

    # écrire un enregistrement dans la page
    def set_record(self, slot, record_bytes): # record_bytes = bytes de l'enregistrement
        start = slot * RECORD_SIZE
        end = start + RECORD_SIZE
        self.data[start:end] = record_bytes


class DiskManager:
    # gère la lecture/écriture des pages sur disque
    def __init__(self, filename):
        self.filename = filename

    def read_page(self, page_id): # lit une page depuis le disque
        with open(self.filename, "rb") as f:
            f.seek(page_id * PAGE_SIZE)
            data = f.read(PAGE_SIZE)
        page = Page(page_id)
        page.data[:] = data
        return page

    def write_page(self, page): # écrit une page sur disque
        with open(self.filename, "r+b") as f:
            f.seek(page.page_id * PAGE_SIZE)
            f.write(page.data)

    def get_page_count(self): # nombre de pages dans le fichier
        try:
            with open(self.filename, "rb") as f:
                size = len(f.read())
            return size // PAGE_SIZE
        except FileNotFoundError:
            return 0

    def append_empty_page(self): # ajoute une page vide à la fin du fichier
        page_id = self.get_page_count()
        page = Page(page_id)
        with open(self.filename, "ab") as f:
            f.write(page.data)
        return page


def encode_record(text):
    b = text.encode("utf-8")
    return b.ljust(RECORD_SIZE, b'\x00') # padding avec des null bytes


def decode_record(raw):
    return raw.rstrip(b'\x00').decode("utf-8") # enlever padding
class FileManager:
    def __init__(self, filename):
        self.filename = filename
        self.PAGE_SIZE = 4096
        self.RECORD_SIZE = 100

        try:
            open(filename, 'x').close()
        except:
            pass

    def read_record_bytes(self, record_id):
        position = record_id * self.RECORD_SIZE
        with open(self.filename, 'rb') as f:
            f.seek(position)
            return f.read(self.RECORD_SIZE)

    def append_record_bytes(self, data):
        with open(self.filename, 'ab') as f:
            f.write(data)

    def read_page_bytes(self, page_id):
        with open(self.filename, 'rb') as f:
            f.seek(page_id * self.PAGE_SIZE)
            data = f.read(self.PAGE_SIZE)

        if len(data) < self.PAGE_SIZE:
            data += b'\x00' * (self.PAGE_SIZE - len(data))
        return data

    def write_page_bytes(self, page_id, data):
        with open(self.filename, 'rb') as f:
            f.seek(0, 2)
            size = f.tell()

        needed_size = (page_id + 1) * self.PAGE_SIZE
        if size < needed_size:
            with open(self.filename, 'ab') as f:
                f.write(b'\x00' * (needed_size - size))

        with open(self.filename, 'r+b') as f:
            f.seek(page_id * self.PAGE_SIZE)
            f.write(data)

    def file_size(self):
        with open(self.filename, 'rb') as f:
            f.seek(0, 2)
            return f.tell()

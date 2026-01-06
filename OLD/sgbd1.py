class MiniSGBD:
    def __init__(self, filename):
        self.filename = filename
        self.PAGE_SIZE = 4096
        self.RECORD_SIZE = 100
        self.buffer={}
        self.dirty_pages = set()
        self.transactional_pages = set()
        self.in_transaction = False 
        self.transaction_record_count = 0  # Compteur des enregistrements dans la transaction

        # Create empty file if it doesn't exist
        try:
            open(filename, 'x').close()
        except:
            pass  # File already exists
    
    def insertRecord(self, data):

        data_bytes = data.encode('utf-8')
        
        if len(data_bytes) < 100:
            data_bytes += b'\x00' * (100 - len(data_bytes))
        else:
            data_bytes = data_bytes[:100]
        
        if self.in_transaction:
            # Utiliser le compteur en mémoire
            record_count = self.transaction_record_count
            page_id = record_count // 40
            position_in_page = (record_count % 40) * 100
            
            page_data = self.FIX(page_id)
            page_data[position_in_page:position_in_page + 100] = data_bytes
            self.USE(page_id)
            self.transactional_pages.add(page_id)
            
            self.transaction_record_count += 1  # Incrémenter
        else:
            with open(self.filename, 'ab') as f:
                f.write(data_bytes)

    def readRecord(self, record_id):
        # Go to the right position and read 100 bytes
        position = record_id * 100
        
        with open(self.filename, 'rb') as f:
            f.seek(position)
            data = f.read(100)
        
        # Convert back to string and remove zeros
        return data.decode('utf-8').rstrip('\x00')
    
    def getPage(self, page_number):
        records_per_page = 4096 // 100  # 40 records
        start_record = page_number * records_per_page
        
        page_records = []
        for i in range(40):  # Try to read 40 records
            try:
                record = self.readRecord(start_record + i)
                if record:
                    page_records.append(record)
            except:
                break  # No more records
        
        return page_records
    def FIX(self, page_id):
        if page_id not in self.buffer:
            # Lire depuis le disque
            with open(self.filename, 'rb') as f:
                f.seek(page_id * self.PAGE_SIZE)
                data = f.read(self.PAGE_SIZE)
                # Remplir avec des zéros si pas assez
                if len(data) < self.PAGE_SIZE:
                    data += b'\x00' * (self.PAGE_SIZE - len(data))
                self.buffer[page_id] = bytearray(data)
               
        return self.buffer[page_id]
    
    def UNFIX(self, page_id):
        print("UNFIX called for page:", page_id)
        # compteur a suivre sen avancant jcp quoi faire
        
    def USE(self, page_id):
        # Mark the page as dirty (modified)
        if page_id not in self.buffer:
            return # Page not in buffer
              
        self.dirty_pages.add(page_id)

    def FORCE(self, page_id):
        # Write the page to disk if it exists in buffer
        if page_id not in self.buffer:
            return
        
        # Extend file if needed
        with open(self.filename, 'rb') as f:
            f.seek(0, 2) 
            current_size = f.tell()
        
        needed_size = (page_id + 1) * self.PAGE_SIZE
        if current_size < needed_size:
            with open(self.filename, 'ab') as f:
                f.write(b'\x00' * (needed_size - current_size))
        
        # Write the page
        with open(self.filename, 'r+b') as f:
            f.seek(page_id * self.PAGE_SIZE)
            f.write(self.buffer[page_id])
        
        # Remove from dirty pages
    
        self.dirty_pages.remove(page_id)

    def insertRecordSync(self, data):
        # Prepare data
        data_bytes = data.encode('utf-8')
        if len(data_bytes) < 100:
            data_bytes += b'\x00' * (100 - len(data_bytes))
        else:
            data_bytes = data_bytes[:100]
        
        # Find position
        with open(self.filename, 'rb') as f:
            f.seek(0, 2)
            file_size = f.tell()
        
        record_count = file_size // 100
        page_id = record_count // 40
        position_in_page = (record_count % 40) * 100
        
        # Use buffer
        page_data = self.FIX(page_id)
        page_data[position_in_page:position_in_page + 100] = data_bytes
        self.USE(page_id)
        self.FORCE(page_id)

    def begin(self):
        if self.in_transaction:
            self.commit()
        
        # Initialiser le compteur avec la taille actuelle du fichier
        with open(self.filename, 'rb') as f:
            f.seek(0, 2)
            file_size = f.tell()
        self.transaction_record_count = file_size // 100
        
        self.in_transaction = True
        self.transactional_pages = set()
        print("Transaction started")

    def commit(self):
        if not self.in_transaction:
            return
        
        for page_id in self.transactional_pages:
            if page_id in self.dirty_pages:
                self.FORCE(page_id)
        
        self.transactional_pages = set()
        self.in_transaction = False
        print("Transaction committed")

    def rollback(self):
        if not self.in_transaction:
            return
        
        for page_id in self.transactional_pages:
            if page_id in self.buffer:
                del self.buffer[page_id]
            if page_id in self.dirty_pages:
                self.dirty_pages.remove(page_id)
        
        self.transactional_pages = set()
        self.in_transaction = False
        print("Transaction rolled back")
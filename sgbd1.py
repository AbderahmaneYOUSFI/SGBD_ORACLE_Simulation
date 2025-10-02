class MiniSGBD:
    def __init__(self, filename):
        self.filename = filename
        self.PAGE_SIZE = 4096
        self.RECORD_SIZE = 100
        self.buffer={}
        # Create empty file if it doesn't exist
        try:
            open(filename, 'x').close()
        except:
            pass  # File already exists
    
    def insertRecord(self, data):
        # Convert to bytes and make it exactly 100 bytes
        data_bytes = data.encode('utf-8')
        
        if len(data_bytes) < 100:
            data_bytes += b'\x00' * (100 - len(data_bytes))  # Add zeros
        else:
            data_bytes = data_bytes[:100]  # Cut if too long
        
        # Write to end of file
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
                #if len(data) < self.PAGE_SIZE:
                    #data += b'\x00' * (self.PAGE_SIZE - len(data))
                self.buffer[page_id] = bytearray(data)
        
        return self.buffer[page_id]
db = MiniSGBD("etudiants.db")
page_data = db.FIX(0)
print(page_data)
print (len(page_data))
print(page_data.decode('utf-8').rstrip('\x00'))

        
        
        


        




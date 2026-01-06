from OLD.MiniSGBD import MiniSGBD

# ce fichier permet de tester les fonctionnalités du miniSGBD
db = MiniSGBD("etudiants.db")

# Insert 105 students
for i in range(1, 106):
    db.insertRecord(f"Etudiant {i}")

# Read record 41 (42nd student)
print("Record 42:", db.readRecord(41))

# Read pages
print("Page 0:", db.getPage(0))
print("Page 1:", db.getPage(1))
print("Page 2:", db.getPage(2))

# FIX page 2
page_dataA = db.FIX(2)
print("Page 2 loaded, size:", len(page_dataA))

# Test USE (mark as dirty)
db.USE(2)
print("Page 2 marked as dirty")

# Check dirty pages via buffer
print("Dirty pages:", db.buffer.dirty_pages)

# Test FORCE (write to disk)
db.FORCE(2)
print("Page 2 written to disk")
print("Dirty pages after FORCE:", db.buffer.dirty_pages)

# Test UNFIX
db.UNFIX(2)
print("Page 2 unfixed")

print("\n=== Testing insertRecordSync ===")
# Insert a new record synchronously
db.insertRecordSync("Etudiant 106 SYNC")
print("Record 106 inserted synchronously")

# Verify it was written
print("Record 106:", db.readRecord(105))

# Show buffer status
print("\nBuffer contains pages:", list(db.buffer.buffer.keys()))

# Test ROLLBACK
print("\n=== Test ROLLBACK ===")
db2 = MiniSGBD("etudiants2.db")
db2.begin()
db2.insertRecord("Etudiant 200")
db2.insertRecord("Etudiant 201")
db2.rollback()
print("Pages transactionnelles après rollback:", db2.tx.transactional_pages)

# Test COMMIT
print("\n=== Test COMMIT ===")
db2.begin()
db2.insertRecord("Etudiant 202")
db2.insertRecord("Etudiant 203")
db2.commit()
print("Pages transactionnelles après commit:", db2.tx.transactional_pages)

# Vérifier que 202 et 203 sont bien là
try:
    print("Record 202:", db2.readRecord(0))
    print("Record 203:", db2.readRecord(1))
except:
    print("Records not found")

from sgbd1 import *
#ce fichier permet de tester les fonctionnalites du miniSGBD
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


print("Page 5:", db.getPage(5))

page_dataA = db.FIX(2)
print (len(page_dataA))
    
    # Tester les primitives


page_data = db.FIX(2)
print("Page 2 loaded, size:", len(page_data))

# Test USE (mark as dirty)
db.USE(2)
print("Page 2 marked as dirty")

# Check dirty pages
if hasattr(db, 'dirty_pages'):
    print("Dirty pages:", db.dirty_pages)

# Test FORCE (write to disk)
db.FORCE(2)
print("Page 2 written to disk")
print("Dirty pages after FORCE:", db.dirty_pages if hasattr(db, 'dirty_pages') else "none")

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
print("\nBuffer contains pages:", list(db.buffer.keys()))
    
from sgbd1 import *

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
    
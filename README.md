### The NEW file is the most complet project using main2


## Auteur YOUSFI Abderrahmane


# 📘 Mini‑SGBD 

Ce projet implémente un **Mini SGBD pédagogique** inspiré du fonctionnement réel des systèmes de gestion de bases de données (Oracle, PostgreSQL).  
Il couvre les notions essentielles vues en cours : **pages**, **buffer**, **transactions**, **TIV**, **verrous**, **journalisation** et **recovery**.

---

## Architecture générale

Le Mini‑SGBD est composé de plusieurs modules :

- **DiskManager** : gère les pages stockées sur disque  
- **BufferManager (TIA)** : cache mémoire contenant les pages utilisées  
- **TIVBuffer** : stocke les *images avant* pour permettre le rollback  
- **LockManager** : gère les verrous sur les enregistrements  
- **LogManager** : écrit les opérations dans le journal (log.txt)  
- **TransactionManager** : gère begin / commit / rollback  
- **MiniSGBD** : point d’entrée regroupant tous les composants

---

## Format des données

- Une page fait **4096 octets**  
- Un enregistrement fait **100 octets**  
- Une page contient donc **40 records**  
- Les records sont stockés en **bytes**, avec remplissage `\x00`

---

## Transactions (ACID)

Le Mini‑SGBD supporte :

- **BEGIN** : démarre une transaction  
- **UPDATE** : écrit dans le buffer + journal  
- **ROLLBACK** : restaure les images avant (TIV)  
- **COMMIT** : valide les modifications et écrit sur disque  

Chaque opération est journalisée pour permettre la récupération.

---

## Journalisation (Write‑Ahead Logging)

Chaque entrée du journal contient :

```
TYPE | TX | (page,slot) | before | after
```

Ce journal permet :

- **REDO** des transactions commit  
- **UNDO** des transactions non commit

---

## Crash & Recovery

Le crash simule la perte :

- du buffer (TIA)  
- du TIV  
- des verrous  

Le disque et le journal restent intacts.

Le `recover()` :

1. Relit le journal  
2. Identifie les transactions commit / non commit  
3. **REDO** les transactions commit  
4. **UNDO** les transactions non commit  

La base revient dans un état **cohérent**, comme dans un vrai SGBD.

---

## Exemple d’utilisation

```python
db = MiniSGBD("etudiants.db")

db.insertRecord("Record_A")
db.tx.begin()
db.updateRecord(0, "Record_A_MODIFIE")
db.tx.rollback()

db.tx.begin()
db.updateRecord(1, "Record_B_FINAL")
db.tx.commit()

db.simulateCrash()
db.recover()
```

---

## Objectif pédagogique

Ce Mini‑SGBD permet de comprendre concrètement :

- la gestion des pages  
- le buffer et les écritures différées  
- les transactions ACID  
- le rôle du TIV  
- la journalisation WAL  
- le recovery après crash  

C’est une base solide pour comprendre les SGBD industriels.


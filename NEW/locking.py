class RecordId:
    def __init__(self, page_id, slot_id):
        self.page_id = page_id # page contenant l'enregistrement
        self.slot_id = slot_id # numéro de l'enregistrement dans la page

    def __hash__(self): # permettre l'utilisation dans un set
        return hash((self.page_id, self.slot_id))

    def __eq__(self, other): # comparaison entre deux RecordId
        return (self.page_id, self.slot_id) == (other.page_id, other.slot_id)
    
    def serialize(self): # représentation en chaîne de caractères
        return f"({self.page_id},{self.slot_id})"



class LockManager:
    def __init__(self):
        self.locks = set() # ensemble des RecordId verrouillés

    def lock(self, rid): # verrouiller un RecordId
        if rid in self.locks:
            return False
        self.locks.add(rid)
        return True

    def unlock(self, rid): # libérer le verrou sur un RecordId
        self.locks.discard(rid)

    def unlock_all(self): # libérer tous les verrous
        self.locks.clear()
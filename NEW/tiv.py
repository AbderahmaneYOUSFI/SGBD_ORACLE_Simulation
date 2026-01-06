class TIVBuffer:
    def __init__(self):
        self.before = {}  # page_id → copie de la page

    def save_before(self, page): # sauvegarder l'état avant modification
        if page.page_id not in self.before:
            import copy
            self.before[page.page_id] = copy.deepcopy(page) # copie profonde

    def get_before(self, page_id):
        return self.before.get(page_id) # retourne None si pas trouvé

    def clear(self):
        self.before.clear() # vider le TIV
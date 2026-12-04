class InputError(ValueError):
    def __init__(self, field, message):
        super().__init__(message)
        self.field = field
        self.message = message

    def payload(self):
        return {"field": self.field, "message": self.message}

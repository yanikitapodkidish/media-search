class InvalidFileFormat(ValueError):
    def __init__(self, message):
        super().__init__(message)
        self.msgfmt = message

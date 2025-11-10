class InvalidPhoneNumberException(Exception):
    pass


class InvalidBirthdayFormatException(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class InvalidEmailFormatException(Exception):
    pass
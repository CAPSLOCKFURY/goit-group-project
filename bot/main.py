import pickle
from typing import Tuple

from bot.handlers import AddCommandHandler, AddNumberCommandHandler, EditNumberCommandHandler, \
    EditBirthdayCommandHandler, ShowRecordCommandHandler, AllCommandHandler, UpcomingBirthdaysCommandHandler, \
    ExitCommandHandler, RemoveCommandHandler, EditEmailCommandHandler, AddAddressCommandHandler, \
    EditAddressCommandHandler, SearchCommandHandler
from addressbook import AddressBook
import atexit


class MainController:
    __address_book_file_name = "address_book.pkl"

    def __init__(self):
        self.address_book = self.__load_address_book()
        self.command_registry = {
            "add": AddCommandHandler(self.address_book),
            "remove": RemoveCommandHandler(self.address_book),
            "all": AllCommandHandler(self.address_book),
            "search": SearchCommandHandler(self.address_book),
            "show-record": ShowRecordCommandHandler(self.address_book),
            "add-number": AddNumberCommandHandler(self.address_book),
            "edit-number": EditNumberCommandHandler(self.address_book),
            "add-address": AddAddressCommandHandler(self.address_book),
            "edit-address": EditAddressCommandHandler(self.address_book),
            "edit-email": EditEmailCommandHandler(self.address_book),
            "edit-birthday": EditBirthdayCommandHandler(self.address_book),
            "upcoming-birthdays": UpcomingBirthdaysCommandHandler(self.address_book),
            "exit": ExitCommandHandler(),
        }
        # Save all data on exit, even when program closed not though exit command
        atexit.register(self.__save_address_book)

    def main_loop(self):
        print("Welcome to the assistant bot!")
        while True:
            user_input = input("Enter a command: \n")
            command, arguments = self.__parse_input(user_input)
            command_result = self.__call_command(command, arguments)
            print(command_result + "\n")

    def __parse_input(self, user_input: str) -> Tuple[str, list[str]]:
        command, *arguments = user_input.split(" ")
        return command.lower(), arguments

    def __call_command(self, command_name, arguments) -> str:
        if command_name not in self.command_registry:
            return "Invalid command."
        command_handler = self.command_registry[command_name]
        return command_handler.call_command(arguments)

    def __save_address_book(self):
        with open(self.__address_book_file_name, "wb") as f:
            pickle.dump(self.address_book, f)

    def __load_address_book(self) -> AddressBook:
        try:
            with open(self.__address_book_file_name, "rb") as f:
                return pickle.load(f)
        except FileNotFoundError:
            return AddressBook()


if __name__ == "__main__":
    main_controller = MainController()
    main_controller.main_loop()

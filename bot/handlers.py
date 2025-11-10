import functools
import sys
from collections.abc import Callable
from abc import ABC, abstractmethod
from datetime import timedelta, date
from enum import Enum
from typing import Union

from addressbook import *

default_unexpected_exception_handler: Callable[[Exception], str] = lambda e: "Unexpected exception occurred:" + str(e)


class CommandHandler(ABC):
    invalid_usage_error_message: str = "Invalid command usage"
    unexpected_exception_message_handler: Callable[[Exception], str] = default_unexpected_exception_handler

    def call_command(self, arguments: list[str]):
        try:
            return self._execute(*arguments)
        except TypeError:
            return self.invalid_usage_error_message
        except Exception as e:
            return self.unexpected_exception_message_handler(e)

    @abstractmethod
    def _execute(self, *args, **kwargs) -> str:
        pass


def handle_validation_errors(func: Callable[..., str]):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except InvalidPhoneNumberException:
            return "Invalid phone number format, must be 10 numbers"
        except InvalidBirthdayFormatException:
            return "Invalid birthday format, must be 'DD.MM.YYYY'"
        except InvalidEmailFormatException:
            return "Invalid email format"

    return wrapper


class AddCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: add [name]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str) -> str:
        existing_record = self.address_book.find(name)
        record = existing_record if existing_record else Record(name)
        self.address_book.add_record(record)
        return "Successfully saved record"


class RemoveCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: remove [name]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    def _execute(self, name: str) -> str:
        if name not in self.address_book:
            return f"Record with name {name} doesn't exist"
        else:
            self.address_book.delete(name)
            return "Successfully removed record"


class AllCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, all command doesn't take any arguments"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    def _execute(self) -> str:
        records = self.address_book.all()
        if len(records) == 0:
            return "No saved records"
        else:
            records_string = "\n".join(map(str, records))
            return "All saved records: \n" + records_string


class FieldToSearchEnum(Enum):
    NAME = "name"
    ADDRESS = "address"
    EMAIL = "email"
    PHONE = "phone"


class SearchCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: search [name|address|email|phone] [text to search]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    # if text to search starts with * than search with ends with, if ends with * than search with starts with,
    # if doesn't have * than search by equality
    def _execute(self, field_to_search: str, text_to_search: str) -> str:
        all_records: list[Record] = self.address_book.all()
        if len(all_records) == 0:
            return "No saved records"
        try:
            search_type = FieldToSearchEnum(field_to_search)
        except ValueError:
            return f"You can search only by name|address|email|phone"

        if search_type == FieldToSearchEnum.NAME:
            found_records = self.__search_records(all_records, lambda r: r.name.value, text_to_search)
        elif search_type == FieldToSearchEnum.ADDRESS:
            found_records = self.__search_records(all_records, lambda r: list(map(lambda a: a.value, r.addresses)), text_to_search)
        elif search_type == FieldToSearchEnum.EMAIL:
            found_records = self.__search_records(all_records, lambda r: r.email.value, text_to_search)
        else:
            found_records = self.__search_records(all_records, lambda r: list(map(lambda p: p.value, r.phones)), text_to_search)

        if len(found_records) == 0:
            return "No records found matching the search criteria"
        else:
            return "Found records: \n" + "\n".join(map(str, found_records))

    def __search_records(self, records: list[Record], search_getter: Callable[[Record], Union[str, list[str]]],
                         text_to_search: str) -> list[Record]:
        matching_records: list[Record] = []
        for record in records:
            text_to_check = search_getter(record)
            text_matches = self.__check_text_match(text_to_check, text_to_search)
            if text_matches:
                matching_records.append(record)
        return matching_records

    def __check_text_match(self, text_to_check: Union[str, list[str]], text_to_search: str) -> bool:
        if text_to_search.endswith("*"):
            return self.__check_text_match_startswith(text_to_check, text_to_search[:-1])
        elif text_to_search.startswith("*"):
            return self.__check_text_match_endswith(text_to_check, text_to_search[1:])
        else:
            return self.__check_text_match_equals(text_to_check, text_to_search)

    def __check_text_match_startswith(self, text_to_check: Union[str, list[str]], text_to_search: str) -> bool:
        if type(text_to_check) == list:
            for text in text_to_check:
                if text.startswith(text_to_search):
                    return True
            return False
        else:
            return text_to_check.startswith(text_to_search)

    def __check_text_match_endswith(self, text_to_check: Union[str, list[str]], text_to_search: str) -> bool:
        if type(text_to_check) == list:
            for text in text_to_check:
                if text.endswith(text_to_search):
                    return True
            return False
        else:
            return text_to_check.endswith(text_to_search)

    def __check_text_match_equals(self, text_to_check: Union[str, list[str]], text_to_search: str) -> bool:
        if type(text_to_check) == list:
            for text in text_to_check:
                if text == text_to_search:
                    return True
            return False
        else:
            return text_to_check == text_to_search


class AddNumberCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: add-number [name] [number]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, number: str) -> str:
        existing_record = self.address_book.find(name)
        if not existing_record:
            return f"No record for name {name}"
        else:
            if existing_record.contains_phone(number):
                return f"Phone number {number} already exists for record with name {name}"
            else:
                existing_record.add_phone(number)
                return "Successfully added phone number"


class EditNumberCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: edit-number [name] [old number] [?new number]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, old_number: str, new_number: Optional[str] = None) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            if record.contains_phone(old_number):
                if new_number:
                    record.edit_phone(old_number, new_number)
                    return "Successfully changed phone number"
                else:
                    record.remove_phone(old_number)
                    return "Successfully removed phone number"
            else:
                return f"Old number {old_number} doesn't exist for record with name {name}"


class AddAddressCommandHandler(CommandHandler):
    invalid_usage_error_message = f"Invalid command usage, correct usage: add-address [name] [address]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, address: str) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            if record.contains_address(address):
                return f"Address {address} already exists for record with name {name}"
            else:
                record.add_address(address)
                return "Successfully added address"


class EditAddressCommandHandler(CommandHandler):
    invalid_usage_error_message = f"Invalid command usage, correct usage: edit-address [name] [old address] [?new address]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, old_address: str, new_address: Optional[str]) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            if record.contains_address(old_address):
                if new_address:
                    record.edit_address(old_address, new_address)
                    return "Successfully changed address"
                else:
                    record.remove_address(old_address)
                    return "Successfully removed address"
            else:
                return f"Old address {old_address} doesn't exist for record with name {name}"


class EditEmailCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: edit-email [name] [?new email]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, new_email: Optional[str] = None) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            if new_email:
                record.edit_email(new_email)
                return "Successfully changed email"
            else:
                record.remove_email()
                return "Successfully removed email"


class EditBirthdayCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage edit-birthday [name] [?birthday]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    @handle_validation_errors
    def _execute(self, name: str, birthday: Optional[str]) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            if birthday:
                record.add_birthday(birthday)
                self.address_book.add_record(record)
                return "Successfully saved birthday"
            else:
                record.remove_birthday()
                return "Successfully removed birthday"


class ShowRecordCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, correct usage: show-record [name]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    def _execute(self, name: str) -> str:
        record = self.address_book.find(name)
        if not record:
            return f"Record for name {name}, doesn't exist"
        else:
            return str(record)


class UpcomingBirthdaysCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, upcoming-birthdays [days ahead]"

    def __init__(self, address_book: AddressBook):
        self.address_book = address_book

    def _execute(self, days_ahead: int) -> str:
        today = datetime.today().date()
        records_with_birthdays = list(filter(lambda record: record.birthday is not None, self.address_book.all()))
        upcoming = []

        for record in records_with_birthdays:
            birthday = record.birthday.value
            birthday_this_year = self.__get_birthday_this_year(birthday, today)

            days_to_birthday_this_year = (birthday_this_year - today).days
            if 0 <= days_to_birthday_this_year <= days_ahead:
                congratulation_date = self.__get_congratulation_date(birthday)
                upcoming.append((record, congratulation_date.strftime("%d.%m.%Y")))

        if len(upcoming) == 0:
            return f"No upcoming birthdays in {days_ahead} days ahead"
        else:
            return f"Upcoming birthdays in {days_ahead} days ahead: \n" + "\n".join(
                f"Name: {record_with_congratulation_date[0].name.value}, congratulation date: {record_with_congratulation_date[1]}"
                for record_with_congratulation_date in upcoming)

    def __get_birthday_this_year(self, birthday: date, today: date) -> date:
        birthday_this_year = birthday.replace(year=today.year)
        if birthday_this_year < today:
            birthday_this_year = birthday_this_year.replace(year=today.year + 1)
        return birthday_this_year

    def __get_congratulation_date(self, birthday: date) -> date:
        if birthday.weekday() == 5:  # субота
            return birthday + timedelta(days=2)
        elif birthday.weekday() == 6:  # неділя
            return birthday + timedelta(days=1)
        else:
            return birthday


class ExitCommandHandler(CommandHandler):
    invalid_usage_error_message = "Invalid command usage, exit command doesn't take any arguments"

    def _execute(self) -> str:
        sys.exit(0)

from collections import UserDict
from typing import Optional

from fields import *


class Record:
    def __init__(self, name: str):
        self.name: Name = Name(name)
        self.email: Optional[Email] = None
        self.phones: list[Phone] = []
        self.addresses: list[Address] = []
        self.birthday: Optional[Birthday] = None

    def edit_email(self, new_email: str) -> None:
        self.email = Email(new_email)

    def remove_email(self) -> None:
        self.email = None

    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        self.phones.remove(Phone(old_phone))
        self.phones.append(Phone(new_phone))

    def remove_phone(self, phone: str) -> None:
        self.phones.remove(Phone(phone))

    def contains_phone(self, phone: str) -> bool:
        return phone in map(lambda p: p.value, self.phones)

    def add_address(self, address: str) -> None:
        self.addresses.append(Address(address))

    def edit_address(self, old_address: str, new_address: str) -> None:
        self.addresses.remove(Address(old_address))
        self.addresses.append(Address(new_address))

    def contains_address(self, address: str) -> bool:
        return address in map(lambda a: a.value, self.addresses)

    def remove_address(self, address: str) -> None:
        self.addresses.remove(Address(address))

    def add_birthday(self, birthday: str) -> None:
        self.birthday = Birthday(birthday)

    def remove_birthday(self) -> None:
        self.birthday = None

    def __str__(self):
        name = self.name.value
        email = self.email.value if self.email else "None"
        phones = '; '.join(p.value for p in self.phones) if len(self.phones) > 0 else "None"
        addresses = "; ".join(a.value for a in self.addresses) if len(self.addresses) > 0 else "None"
        birthday = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "None"
        return f"Contact name: {name}, email: {email}, phones: {phones}, addresses: {addresses}, birthday: {birthday}"


class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        self[record.name.value] = record

    def find(self, name: str) -> Optional[Record]:
        return self.get(name, None)

    def delete(self, name: str) -> None:
        del self[name]

    def all(self) -> list[Record]:
        return list(self.values())

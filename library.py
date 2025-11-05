import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from typing import List, Optional
import os


class LibraryException(Exception):
    pass


class BookNotFoundException(LibraryException):
    pass


class ReaderNotFoundException(LibraryException):
    pass


class BookAlreadyBorrowedException(LibraryException):
    pass


class InvalidDateException(LibraryException):
    pass


class FileOperationException(LibraryException):
    pass


class Book:
    def __init__(self, book_id: int, title: str, author: str, year: int, isbn: str):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year = year
        self.isbn = isbn
        self.is_borrowed = False

    def to_dict(self) -> dict:
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'year': self.year,
            'isbn': self.isbn,
            'is_borrowed': self.is_borrowed
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        book = cls(
            data['book_id'],
            data['title'],
            data['author'],
            data['year'],
            data['isbn']
        )
        book.is_borrowed = data.get('is_borrowed', False)
        return book

    def __str__(self):
        status = "Выдана" if self.is_borrowed else "Доступна"
        return f"{self.title} - {self.author} ({self.year}) [{status}]"


class Reader:
    def __init__(self, reader_id: int, name: str, email: str, phone: str):
        self.reader_id = reader_id
        self.name = name
        self.email = email
        self.phone = phone

    def to_dict(self) -> dict:
        return {
            'reader_id': self.reader_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Reader':
        return cls(
            data['reader_id'],
            data['name'],
            data['email'],
            data['phone']
        )

    def __str__(self):
        return f"{self.name} ({self.email})"


class BorrowRecord:
    def __init__(self, record_id: int, book_id: int, reader_id: int,
                 borrow_date: str, return_date: Optional[str] = None):
        self.record_id = record_id
        self.book_id = book_id
        self.reader_id = reader_id
        self.borrow_date = borrow_date
        self.return_date = return_date

    def to_dict(self) -> dict:
        return {
            'record_id': self.record_id,
            'book_id': self.book_id,
            'reader_id': self.reader_id,
            'borrow_date': self.borrow_date,
            'return_date': self.return_date
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'BorrowRecord':
        return cls(
            data['record_id'],
            data['book_id'],
            data['reader_id'],
            data['borrow_date'],
            data.get('return_date')
        )


class Library:
    def __init__(self):
        self.books: List[Book] = []
        self.readers: List[Reader] = []
        self.borrow_records: List[BorrowRecord] = []
        self.next_book_id = 1
        self.next_reader_id = 1
        self.next_record_id = 1

    def add_book(self, title: str, author: str, year: int, isbn: str) -> Book:
        try:
            book = Book(self.next_book_id, title, author, year, isbn)
            self.books.append(book)
            self.next_book_id += 1
            return book
        except Exception as e:
            raise LibraryException(f"Ошибка при добавлении книги: {str(e)}")

    def add_reader(self, name: str, email: str, phone: str) -> Reader:
        try:
            reader = Reader(self.next_reader_id, name, email, phone)
            self.readers.append(reader)
            self.next_reader_id += 1
            return reader
        except Exception as e:
            raise LibraryException(f"Ошибка при добавлении читателя: {str(e)}")

    def find_book(self, book_id: int) -> Book:
        for book in self.books:
            if book.book_id == book_id:
                return book
        raise BookNotFoundException(f"Книга с ID {book_id} не найдена")

    def find_reader(self, reader_id: int) -> Reader:
        for reader in self.readers:
            if reader.reader_id == reader_id:
                return reader
        raise ReaderNotFoundException(f"Читатель с ID {reader_id} не найден")

    def borrow_book(self, book_id: int, reader_id: int, borrow_date: str = None) -> BorrowRecord:
        try:
            book = self.find_book(book_id)
            reader = self.find_reader(reader_id)

            if book.is_borrowed:
                raise BookAlreadyBorrowedException(f"Книга '{book.title}' уже выдана")

            if borrow_date is None:
                borrow_date = datetime.now().strftime("%Y-%m-%d")

            try:
                datetime.strptime(borrow_date, "%Y-%m-%d")
            except ValueError:
                raise InvalidDateException("Неверный формат даты. Используйте YYYY-MM-DD")

            record = BorrowRecord(
                self.next_record_id,
                book_id,
                reader_id,
                borrow_date
            )

            book.is_borrowed = True
            self.borrow_records.append(record)
            self.next_record_id += 1

            return record

        except (BookNotFoundException, ReaderNotFoundException,
                BookAlreadyBorrowedException, InvalidDateException):
            raise
        except Exception as e:
            raise LibraryException(f"Ошибка при выдаче книги: {str(e)}")

    def return_book(self, book_id: int, return_date: str = None) -> None:
        try:
            book = self.find_book(book_id)

            if return_date is None:
                return_date = datetime.now().strftime("%Y-%m-%d")

            try:
                datetime.strptime(return_date, "%Y-%m-%d")
            except ValueError:
                raise InvalidDateException("Неверный формат даты. Используйте YYYY-MM-DD")

            active_record = None
            for record in self.borrow_records:
                if record.book_id == book_id and record.return_date is None:
                    active_record = record
                    break

            if active_record:
                active_record.return_date = return_date
                book.is_borrowed = False
            else:
                raise LibraryException(f"Не найдена активная запись о выдаче для книги ID {book_id}")

        except (BookNotFoundException, InvalidDateException):
            raise
        except Exception as e:
            raise LibraryException(f"Ошибка при возврате книги: {str(e)}")

    def get_available_books(self) -> List[Book]:
        return [book for book in self.books if not book.is_borrowed]

    def get_borrowed_books(self) -> List[Book]:
        return [book for book in self.books if book.is_borrowed]

    def save_to_json(self, filename: str) -> None:
        try:
            data = {
                'books': [book.to_dict() for book in self.books],
                'readers': [reader.to_dict() for reader in self.readers],
                'borrow_records': [record.to_dict() for record in self.borrow_records],
                'next_ids': {
                    'book_id': self.next_book_id,
                    'reader_id': self.next_reader_id,
                    'record_id': self.next_record_id
                }
            }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

        except Exception as e:
            raise FileOperationException(f"Ошибка сохранения в JSON: {str(e)}")

    def load_from_json(self, filename: str) -> None:
        try:
            if not os.path.exists(filename):
                raise FileOperationException(f"Файл {filename} не существует")

            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.books = [Book.from_dict(book_data) for book_data in data['books']]
            self.readers = [Reader.from_dict(reader_data) for reader_data in data['readers']]
            self.borrow_records = [BorrowRecord.from_dict(record_data) for record_data in data['borrow_records']]

            if 'next_ids' in data:
                self.next_book_id = data['next_ids']['book_id']
                self.next_reader_id = data['next_ids']['reader_id']
                self.next_record_id = data['next_ids']['record_id']
            else:
                self.next_book_id = max([book.book_id for book in self.books], default=0) + 1
                self.next_reader_id = max([reader.reader_id for reader in self.readers], default=0) + 1
                self.next_record_id = max([record.record_id for record in self.borrow_records], default=0) + 1

        except Exception as e:
            raise FileOperationException(f"Ошибка загрузки из JSON: {str(e)}")

    def save_to_xml(self, filename: str) -> None:
        try:
            root = ET.Element('library')

            books_elem = ET.SubElement(root, 'books')
            for book in self.books:
                book_elem = ET.SubElement(books_elem, 'book')
                for key, value in book.to_dict().items():
                    child = ET.SubElement(book_elem, key)
                    child.text = str(value)

            readers_elem = ET.SubElement(root, 'readers')
            for reader in self.readers:
                reader_elem = ET.SubElement(readers_elem, 'reader')
                for key, value in reader.to_dict().items():
                    child = ET.SubElement(reader_elem, key)
                    child.text = str(value)

            records_elem = ET.SubElement(root, 'borrow_records')
            for record in self.borrow_records:
                record_elem = ET.SubElement(records_elem, 'record')
                for key, value in record.to_dict().items():
                    child = ET.SubElement(record_elem, key)
                    child.text = str(value) if value is not None else ''

            ids_elem = ET.SubElement(root, 'next_ids')
            ET.SubElement(ids_elem, 'book_id').text = str(self.next_book_id)
            ET.SubElement(ids_elem, 'reader_id').text = str(self.next_reader_id)
            ET.SubElement(ids_elem, 'record_id').text = str(self.next_record_id)

            xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(xml_str)

        except Exception as e:
            raise FileOperationException(f"Ошибка сохранения в XML: {str(e)}")

    def load_from_xml(self, filename: str) -> None:
        try:
            if not os.path.exists(filename):
                raise FileOperationException(f"Файл {filename} не существует")

            tree = ET.parse(filename)
            root = tree.getroot()

            self.books = []
            self.readers = []
            self.borrow_records = []

            books_elem = root.find('books')
            if books_elem is not None:
                for book_elem in books_elem.findall('book'):
                    book_data = {}
                    for child in book_elem:
                        if child.tag == 'is_borrowed':
                            book_data[child.tag] = child.text.lower() == 'true'
                        elif child.tag == 'year' or child.tag == 'book_id':
                            book_data[child.tag] = int(child.text)
                        else:
                            book_data[child.tag] = child.text
                    self.books.append(Book.from_dict(book_data))

            readers_elem = root.find('readers')
            if readers_elem is not None:
                for reader_elem in readers_elem.findall('reader'):
                    reader_data = {}
                    for child in reader_elem:
                        if child.tag == 'reader_id':
                            reader_data[child.tag] = int(child.text)
                        else:
                            reader_data[child.tag] = child.text
                    self.readers.append(Reader.from_dict(reader_data))

            records_elem = root.find('borrow_records')
            if records_elem is not None:
                for record_elem in records_elem.findall('record'):
                    record_data = {}
                    for child in record_elem:
                        if child.tag in ['record_id', 'book_id', 'reader_id']:
                            record_data[child.tag] = int(child.text) if child.text else 0
                        else:
                            record_data[child.tag] = child.text if child.text else None
                    self.borrow_records.append(BorrowRecord.from_dict(record_data))

            ids_elem = root.find('next_ids')
            if ids_elem is not None:
                self.next_book_id = int(ids_elem.find('book_id').text)
                self.next_reader_id = int(ids_elem.find('reader_id').text)
                self.next_record_id = int(ids_elem.find('record_id').text)
            else:
                self.next_book_id = max([book.book_id for book in self.books], default=0) + 1
                self.next_reader_id = max([reader.reader_id for reader in self.readers], default=0) + 1
                self.next_record_id = max([record.record_id for record in self.borrow_records], default=0) + 1

        except Exception as e:
            raise FileOperationException(f"Ошибка загрузки из XML: {str(e)}")

    def display_info(self):
        print("\n=== ИНФОРМАЦИЯ О БИБЛИОТЕКЕ ===")
        print(f"Книг в каталоге: {len(self.books)}")
        print(f"Читателей: {len(self.readers)}")
        print(f"Записей о выдаче: {len(self.borrow_records)}")
        print(f"Доступно книг: {len(self.get_available_books())}")
        print(f"Выдано книг: {len(self.get_borrowed_books())}")
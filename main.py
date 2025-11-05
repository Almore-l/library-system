from library import Library, BookNotFoundException, ReaderNotFoundException, BookAlreadyBorrowedException, \
    InvalidDateException, FileOperationException, LibraryException


def main():
    library = Library()

    while True:
        try:
            print("\n=== БИБЛИОТЕЧНАЯ СИСТЕМА ===")
            print("1. Добавить книгу")
            print("2. Добавить читателя")
            print("3. Выдать книгу")
            print("4. Вернуть книгу")
            print("5. Показать доступные книги")
            print("6. Сохранить в JSON")
            print("7. Загрузить из JSON")
            print("8. Сохранить в XML")
            print("9. Загрузить из XML")
            print("10. Информация о библиотеке")
            print("0. Выход")

            choice = input("Выберите действие: ")

            if choice == '1':
                title = input("Название: ")
                author = input("Автор: ")
                year = int(input("Год: "))
                isbn = input("ISBN: ")
                book = library.add_book(title, author, year, isbn)
                print(f"Книга добавлена: {book}")

            elif choice == '2':
                name = input("Имя: ")
                email = input("Email: ")
                phone = input("Телефон: ")
                reader = library.add_reader(name, email, phone)
                print(f"Читатель добавлен: {reader}")

            elif choice == '3':
                book_id = int(input("ID книги: "))
                reader_id = int(input("ID читателя: "))
                borrow_date = input("Дата выдачи (YYYY-MM-DD, Enter для сегодня): ") or None
                record = library.borrow_book(book_id, reader_id, borrow_date)
                print(f"Книга выдана. ID записи: {record.record_id}")

            elif choice == '4':
                book_id = int(input("ID книги для возврата: "))
                return_date = input("Дата возврата (YYYY-MM-DD, Enter для сегодня): ") or None
                library.return_book(book_id, return_date)
                print("Книга возвращена")

            elif choice == '5':
                available_books = library.get_available_books()
                print("\nДоступные книги:")
                for book in available_books:
                    print(f"  {book}")

            elif choice == '6':
                filename = input("Имя файла JSON: ")
                library.save_to_json(filename)
                print(f"Данные сохранены в {filename}")

            elif choice == '7':
                filename = input("Имя файла JSON: ")
                library.load_from_json(filename)
                print(f"Данные загружены из {filename}")

            elif choice == '8':
                filename = input("Имя файла XML: ")
                library.save_to_xml(filename)
                print(f"Данные сохранены в {filename}")

            elif choice == '9':
                filename = input("Имя файла XML: ")
                library.load_from_xml(filename)
                print(f"Данные загружены из {filename}")

            elif choice == '10':
                library.display_info()

            elif choice == '0':
                break

            else:
                print("Неверный выбор")

        except (BookNotFoundException, ReaderNotFoundException,
                BookAlreadyBorrowedException, InvalidDateException,
                FileOperationException, LibraryException) as e:
            print(f"Ошибка: {e}")
        except ValueError:
            print("Ошибка: Неверный формат числа")
        except KeyboardInterrupt:
            print("\nВыход из программы")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()
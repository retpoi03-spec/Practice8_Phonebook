import csv
import psycopg2
from connect import get_connection

def import_from_csv(filename):
   
    conn = get_connection()
    if conn:
        try:
           
            fnames, lnames, phones = [], [], []
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    fnames.append(row['first_name'])
                    lnames.append(row['last_name'])
                    phones.append(row['phone_number'])

            with conn.cursor() as cur:
               
                cur.execute("CALL bulk_insert_contacts(%s, %s, %s, %s)", 
                            (fnames, lnames, phones, []))
                
                bad_data = cur.fetchone()[0] 
            conn.commit()
            
            print("Массовый импорт завершен.")
            if bad_data:
                print(f"Эти контакты не были добавлены (неверный телефон): {bad_data}")

        except psycopg2.DatabaseError as e:
            print(f"Ошибка БД: {e}")
        finally:
            conn.close()

def add_or_update_contact(fname, lname, phone):
    
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
              
                cur.execute("CALL upsert_contact(%s, %s, %s)", (fname, lname, phone))
            conn.commit()
            print(f"Контакт {fname} успешно добавлен или обновлен.")
        except psycopg2.DatabaseError as e:
            print(f"Ошибка БД: {e}")
        finally:
            conn.close()

def search_contacts(pattern):
    
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                # Вызов функции (через SELECT)
                cur.execute("SELECT * FROM search_contacts(%s)", (pattern,))
                rows = cur.fetchall()
                if not rows:
                    print("Ничего не найдено.")
                for r in rows:
                    print(f"Имя: {r[0]}, Фамилия: {r[1]}, Телефон: {r[2]}")
        except psycopg2.DatabaseError as e:
            print(f"Ошибка БД: {e}")
        finally:
            conn.close()

def show_paginated(limit, offset):
   
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM get_paginated_contacts(%s, %s)", (limit, offset))
                rows = cur.fetchall()
                if not rows:
                    print("Записей больше нет.")
                for r in rows:
                    print(f"Имя: {r[0]}, Фамилия: {r[1]}, Телефон: {r[2]}")
        except psycopg2.DatabaseError as e:
            print(f"Ошибка БД: {e}")
        finally:
            conn.close()

def delete_contact(identifier):
   
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("CALL delete_contact(%s)", (identifier,))
            conn.commit()
            print(f"Запрос на удаление '{identifier}' выполнен.")
        except psycopg2.DatabaseError as e:
            print(f"Ошибка БД: {e}")
        finally:
            conn.close()

def main():
    while True:
        print("\n--- PhoneBook Menu (Practice 8) ---")
        print("1. Импорт из CSV (массовый с валидацией)")
        print("2. Добавить или Обновить контакт (Upsert)")
        print("3. Поиск (Функция)")
        print("4. Показать контакты по страницам (Пагинация)")
        print("5. Удалить контакт (Процедура)")
        print("0. Выход")
        
        choice = input("Выберите действие: ")
        
        if choice == '1':
            import_from_csv('contacts.csv')
        elif choice == '2':
            fn = input("Имя: ")
            ln = input("Фамилия: ")
            ph = input("Телефон: ")
            add_or_update_contact(fn, ln, ph)
        elif choice == '3':
            p = input("Введите имя или телефон для поиска: ")
            search_contacts(p)
        elif choice == '4':
            limit = input("Сколько контактов показать на странице? ")
            offset = input("Сколько контактов пропустить? ")
            if limit.isdigit() and offset.isdigit():
                show_paginated(int(limit), int(offset))
            else:
                print("Пожалуйста, введите числа.")
        elif choice == '5':
            idnt = input("Введите точное имя или телефон для удаления: ")
            delete_contact(idnt)
        elif choice == '0':
            break

if __name__ == "__main__":
    main()
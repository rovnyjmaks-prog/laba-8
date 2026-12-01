import os
import psycopg2

# Налаштування підключення до PostgreSQL (можна задати через змінні середовища)
DB_NAME = os.getenv("DB_NAME", "hospital")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASSWORD", "?Strovniy11")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")


def main():
    """
    Підключення до бази даних «Лікарня» та виконання базових CRUD-операцій
    над таблицею «Пацієнти» (Варіант 9).
    """
    conn = None
    cur = None
    try:
        # 1–2. Встановлення з'єднання з базою даних
        conn = psycopg2.connect(
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT,
        )
        print("Успішне підключення до бази даних.")
        cur = conn.cursor()

        # 3. Створення таблиці «Пацієнти» (id SERIAL PRIMARY KEY + поля за варіантом 9)
        create_table_query = """
        CREATE TABLE IF NOT EXISTS patients (
            id SERIAL PRIMARY KEY,
            first_name VARCHAR(100) NOT NULL,
            last_name VARCHAR(100) NOT NULL,
            birth_date DATE NOT NULL,
            medical_card VARCHAR(50) UNIQUE NOT NULL
        );
        """
        cur.execute(create_table_query)
        conn.commit()
        print("Таблиця 'patients' готова до роботи.")

        # 4. Вставка щонайменше 5 рядків даних (ON CONFLICT DO NOTHING для безпечного повторного запуску)
        insert_query = """
        INSERT INTO patients (first_name, last_name, birth_date, medical_card)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (medical_card) DO NOTHING;
        """
        patients_data = [
            ("Олена", "Коваленко", "1995-04-12", "MC-1001"),
            ("Андрій", "Мельник", "1988-11-23", "MC-1002"),
            ("Ірина", "Шевченко", "2001-07-05", "MC-1003"),
            ("Олег", "Бондаренко", "1979-02-18", "MC-1004"),
            ("Марія", "Ткаченко", "1992-09-30", "MC-1005"),
            ("Артем", "Кравченко", "1999-01-15", "MC-1006"),
        ]
        cur.executemany(insert_query, patients_data)
        conn.commit()
        print(f"Додано нових записів: {cur.rowcount}.")

        # 5. Оновлення даних за умовою (наприклад, оновлення медичної картки та дати народження конкретного пацієнта)
        update_query = """
        UPDATE patients
        SET medical_card = %s
        WHERE first_name = %s AND last_name = %s;
        """
        cur.execute(update_query, ("MC-1001-UPD", "Олена", "Коваленко"))
        conn.commit()
        print(f"Оновлено записів: {cur.rowcount}.")

        # 6. Видалення рядка за умовою (наприклад, видалення пацієнта за номером медичної картки)
        delete_query = """
        DELETE FROM patients
        WHERE medical_card = %s;
        """
        cur.execute(delete_query, ("MC-1004",))
        conn.commit()
        print(f"Видалено записів: {cur.rowcount}.")

        # 7. Вибірка даних: усі записи, фільтрація за умовою та сортування
        print("\n--- Усі пацієнти (сортування за прізвищем) ---")
        cur.execute("SELECT id, first_name, last_name, birth_date, medical_card FROM patients ORDER BY last_name ASC;")
        for row in cur.fetchall():
            print(f"ID: {row[0]} | {row[1]} {row[2]} | Народж.: {row[3]} | Картка: {row[4]}")

        print("\n--- Пацієнти, народжені після 1990-01-01 (сортування за датою народження) ---")
        cur.execute(
            """
            SELECT id, first_name, last_name, birth_date, medical_card
            FROM patients
            WHERE birth_date > %s
            ORDER BY birth_date ASC;
            """,
            ("1990-01-01",),
        )
        for row in cur.fetchall():
            print(f"ID: {row[0]} | {row[1]} {row[2]} | Народж.: {row[3]} | Картка: {row[4]}")

        print("\n--- Пацієнти, ім'я яких починається на 'А' (сортування за ім'ям) ---")
        cur.execute(
            """
            SELECT id, first_name, last_name, birth_date, medical_card
            FROM patients
            WHERE first_name ILIKE %s
            ORDER BY first_name ASC, last_name ASC;
            """,
            ("А%",),
        )
        for row in cur.fetchall():
            print(f"ID: {row[0]} | {row[1]} {row[2]} | Народж.: {row[3]} | Картка: {row[4]}")

    except (Exception, psycopg2.DatabaseError) as error:
        if conn is not None:
            conn.rollback()
        print(f"Помилка під час роботи з PostgreSQL: {error}")

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
            print("\nЗ'єднання з базою даних закрито.")


if __name__ == "__main__":
    main()
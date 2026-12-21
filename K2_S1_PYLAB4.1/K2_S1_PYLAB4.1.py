import sqlite3

DB_NAME = "students.db"

def create_and_fill(conn):
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS Enrollments")
    cursor.execute("DROP TABLE IF EXISTS Courses")
    cursor.execute("DROP TABLE IF EXISTS Students")

    cursor.execute("""
        CREATE TABLE Students (
            id    INTEGER PRIMARY KEY,
            name  TEXT,
            age   INTEGER,
            grade TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE Courses (
            id    INTEGER PRIMARY KEY,
            title TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE Enrollments (
            student_id INTEGER NOT NULL,
            course_id  INTEGER NOT NULL,
            FOREIGN KEY (student_id) REFERENCES Students(id),
            FOREIGN KEY (course_id)  REFERENCES Courses(id)
        )
    """)

    students = [
        (1, "Иван Петров", 20, "8"),
        (2, "Анна Сидорова", 19, "9"),
        (3, "Павел Козлов", 22, "7"),
        (4, "Мария Новик", 21, "10"),
        (5, "Олег Громов", 23, "6"),
        (6, "Елена Лис", 22, "8"),
        (7, "Дмитрий Орлов", 20, "5"),   
        (8, "Ольга Ким", 24, "7"),       
    ]
    courses = [
        (1, "Программирование"),
        (2, "Математика"),
        (3, "Базы данных"),
        (4, "Английский язык"),
        (5, "Философия"),                
    ]
    enrollments = [
        (1, 1), (1, 3),
        (2, 1), (2, 2),
        (3, 2), (3, 3),
        (4, 1), (4, 4),
        (5, 3),
        (6, 2), (6, 4),
    ]
    cursor.executemany("INSERT INTO Students VALUES (?, ?, ?, ?)", students)
    cursor.executemany("INSERT INTO Courses VALUES (?, ?)", courses)
    cursor.executemany("INSERT INTO Enrollments VALUES (?, ?)", enrollments)

    conn.commit()
    print("Таблицы созданы и заполнены.")

def show_students(conn):
    print("\nТаблица Students:")
    cursor = conn.execute("SELECT id, name, age, grade FROM Students ORDER BY id")
    rows = cursor.fetchall()
    if len(rows) == 0:
        print("Таблица пуста.")
    for row in rows:
        print(f"{row[0]:<3} {row[1]:<20} {row[2]:<4} {row[3]}")

def show_students_courses(conn):
    print("\nСтуденты и их курсы:")
    cursor = conn.execute("""
        SELECT Students.name, Courses.title
        FROM Students
        JOIN Enrollments ON Students.id = Enrollments.student_id
        JOIN Courses     ON Courses.id  = Enrollments.course_id
        ORDER BY Students.name, Courses.title
    """)
    rows = cursor.fetchall()
    if len(rows) == 0:
        print("Записей нет.")
    for name, title in rows:
        print(f"{name:<20} - {title}")

def show_course_counts(conn):
    print("\nКоличество студентов на каждом курсе:")
    cursor = conn.execute("""
        SELECT Courses.title, COUNT(Enrollments.student_id)
        FROM Courses
        LEFT JOIN Enrollments ON Courses.id = Enrollments.course_id
        GROUP BY Courses.id, Courses.title
        ORDER BY Courses.id
    """)
    for title, count in cursor.fetchall():
        print(f"{title:<20} - {count}")

def add_student(conn):
    print("\nДобавление студента")
    name = input("Имя: ").strip()
    if name == "":
        print("Ошибка: имя не может быть пустым.")
        return

    try:
        age = int(input("Возраст: ").strip())
    except ValueError:
        print("Ошибка: возраст должен быть числом.")
        return

    grade = input("Оценка: ").strip()
    if not grade.isdigit():
        print("Ошибка: оценка должна быть числом.")
        return

    cursor = conn.execute("SELECT COUNT(*) FROM Students WHERE name = ?", (name,))
    already_exists = cursor.fetchone()[0] > 0

    if already_exists:
        print(f"Студент «{name}» уже есть в таблице, не добавляем.")
        return

    conn.execute(
        "INSERT INTO Students (name, age, grade) VALUES (?, ?, ?)",
        (name, age, grade),
    )
    conn.commit()
    print(f"Студент «{name}» добавлен.")


def raise_grades(conn):
    cursor = conn.execute("""
        UPDATE Students
        SET grade = CAST(grade AS INTEGER) + 2
        WHERE age > 21
    """)
    conn.commit()
    print(f"\nОценка увеличена на 2 у студентов старше 21 года. Изменено строк: {cursor.rowcount}")


def delete_without_courses(conn):
    cursor = conn.execute("""
        DELETE FROM Students
        WHERE id NOT IN (SELECT student_id FROM Enrollments)
    """)
    conn.commit()
    print(f"\nУдалено студентов без курсов: {cursor.rowcount}")


def main():
    conn = sqlite3.connect(DB_NAME) 

    try:
        while True:
            print("\n ||| МЕНЮ ||| ")   
            print("1. Создать и заполнить таблицы")
            print("2. Студенты и их курсы")
            print("3. Количество студентов на курсах")
            print("4. Добавить студента")
            print("5. Увеличить оценку студентам старше 21 года на 2")
            print("6. Удалить студентов, не записанных ни на один курс")
            print("7. Показать таблицу Students")
            print("0. Выход")

            choice = input("Выберите действие: ").strip()

            try:
                if choice == "1":
                    create_and_fill(conn)
                elif choice == "2":
                    show_students_courses(conn)
                elif choice == "3":
                    show_course_counts(conn)
                elif choice == "4":
                    add_student(conn)
                elif choice == "5":
                    raise_grades(conn)
                elif choice == "6":
                    delete_without_courses(conn)
                elif choice == "7":
                    show_students(conn)
                elif choice == "0":
                    break
                else:
                    print("Неверный выбор. Попробуйте снова.")
            except sqlite3.Error as error:
              
                print(f"Ошибка базы данных: {error}")
                print("Если таблиц нет, сначала выберите пункт 1.")
    finally:
        conn.close() 


if __name__ == "__main__":
    main()

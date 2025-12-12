import pandas as pd
import random
import os
from datetime import datetime
from faker import Faker


def generate_student_data():
    """
    Генерация данных для схемы STUDENT в 10 раз больше исходных
    """
    fake = Faker("en_US")

    specialities = [
        (1, "AUTOMATIC CONTROL SYSTEMS"),
        (2, "COMPUTER MATHEMATICAL SUPPORT"),
        (3, "COMPUTER NETWORKS AND SYSTEMS"),
        (4, "ENTERPRISE ECONOMICS"),
        (5, "SOFTWARE ENGINEERING"),
        (6, "INFORMATION SECURITY"),
        (7, "DATA SCIENCE"),
        (8, "ROBOTICS AND AUTOMATION"),
        (9, "TELECOMMUNICATIONS"),
        (10, "BUSINESS INFORMATICS"),
        (11, "CYBERNETICS"),
        (12, "SYSTEM ANALYSIS"),
    ]

    # Генерация групп
    groups = []
    group_counter = 1
    for spec_num, _ in specialities:
        num_groups_for_spec = random.randint(1, 3)  # 1-3 групп на специальность
        for _ in range(num_groups_for_spec):
            groups.append({"group_num": f"{group_counter}", "spec_num": spec_num})
            group_counter += 1

    # Генерация студентов
    students = []
    student_counter = 1
    for group in groups:
        num_students_in_group = random.randint(10, 30)  # 10-30 студентов в группе
        for _ in range(num_students_in_group):
            gender = random.choice(["M", "F"])

            if gender == "M":
                first_name = fake.first_name_male()
            else:
                first_name = fake.first_name_female()

            patronymic = f"Patronymic_{student_counter}"
            last_name = fake.last_name()

            # Стипендия
            scholarship_options = [0, 150, 200, 250, 300]
            scholarship_weights = [0.3, 0.1, 0.25, 0.2, 0.15]
            scholarship = random.choices(
                scholarship_options, weights=scholarship_weights
            )[0]

            students.append(
                {
                    "stud_num": student_counter,
                    "last_name": last_name,
                    "first_name": first_name,
                    "patronymic": patronymic,
                    "scholarship": scholarship,
                    "group_num": group["group_num"],
                }
            )
            student_counter += 1

    # Генерация преподавателей
    lecturers = []
    lecturer_counter = 1

    # Создаем заведующих кафедрами
    departments = ["DEPARTMENT 1", "DEPARTMENT 2", "DEPARTMENT 3", "DEPARTMENT 4"]
    department_heads = {}

    for dept in departments:
        lecturers.append(
            {
                "lect_num": lecturer_counter,
                "last_name": fake.last_name(),
                "first_name": fake.first_name(),
                "patronymic": f"Patronymic_{lecturer_counter}",
                "hire_date": fake.date_between(start_date="-30y", end_date="-10y"),
                "phone_num": f"2-{random.randint(10, 99)}-{random.randint(10, 99)}-{random.randint(10, 99)}",
                "position": "Professor",
                "department": dept,
                "manager": None,
                "salary": random.randint(4000, 6000),
            }
        )
        department_heads[dept] = lecturer_counter
        lecturer_counter += 1

    # Создаем преподавателей
    positions = ["Associate Professor", "Assistant", "Teacher"]
    for _ in range(86):  # всего 90 преподавателей
        dept = random.choice(departments)
        position = random.choice(positions)

        if position == "Professor":
            salary_range = (4000, 6000)
        elif position == "Associate Professor":
            salary_range = (2500, 3500)
        elif position == "Assistant":
            salary_range = (1500, 2500)
        else:  # Teacher
            salary_range = (2000, 3000)

        # 70% преподавателей имеют руководителя
        manager = department_heads[dept] if random.random() < 0.7 else None

        lecturers.append(
            {
                "lect_num": lecturer_counter,
                "last_name": fake.last_name(),
                "first_name": fake.first_name(),
                "patronymic": f"Patronymic_{lecturer_counter}",
                "hire_date": fake.date_between(start_date="-20y", end_date="-1y"),
                "phone_num": f"2-{random.randint(10, 99)}-{random.randint(10, 99)}-{random.randint(10, 99)}",
                "position": position,
                "department": dept,
                "manager": manager,
                "salary": random.randint(*salary_range),
            }
        )
        lecturer_counter += 1

    # Генерация курсов
    courses = []
    course_counter = 1

    course_titles = [
        "Physics",
        "Chemistry",
        "Mathematics",
        "Philosophy",
        "Economics",
        "Management",
        "Computer Science",
        "Programming",
        "Databases",
        "Algorithms",
        "Networks",
        "Statistics",
        "Linear Algebra",
        "Calculus",
        "Discrete Mathematics",
        "Operating Systems",
        "Software Engineering",
        "Artificial Intelligence",
        "Machine Learning",
        "Data Structures",
        "Web Development",
        "Mobile Development",
        "Computer Graphics",
        "Cybersecurity",
        "Digital Electronics",
        "Control Theory",
        "Signal Processing",
        "Robotics",
        "Embedded Systems",
        "Business Administration",
        "Marketing",
        "Accounting",
        "Finance",
        "Human Resources",
        "Project Management",
    ]

    for _ in range(60):  # 60 курсов
        title = random.choice(course_titles)
        # Некоторые курсы без преподавателя
        lect_num = (
            random.choice([lec["lect_num"] for lec in lecturers])
            if random.random() < 0.9
            else None
        )
        hours = random.choice([17, 34, 51, 68, 85, 102])

        courses.append(
            {
                "course_num": course_counter,
                "title": title,
                "lect_num": lect_num,
                "hours": hours,
            }
        )
        course_counter += 1

    # Генерация учебного плана
    curriculum = []
    for spec_num, _ in specialities:
        num_courses = random.randint(8, 16)
        spec_courses = random.sample([c["course_num"] for c in courses], num_courses)
        for course_num in spec_courses:
            curriculum.append({"spec_num": spec_num, "course_num": course_num})

    # Генерация оценок
    grades = []
    grade_counter = 2000

    # Создаем словарь для быстрого доступа к курсам по специальности
    spec_courses_dict = {}
    for item in curriculum:
        spec_courses_dict.setdefault(item["spec_num"], []).append(item["course_num"])

    # Генерируем оценки для каждого студента
    for student in students:
        # Находим специальность студента через группу
        student_group = next(
            g for g in groups if g["group_num"] == student["group_num"]
        )
        spec_num = student_group["spec_num"]

        # Получаем курсы по специальности студента
        student_courses = spec_courses_dict.get(spec_num, [])

        # Каждый студент имеет оценки по 5-10 курсам
        num_courses = random.randint(5, min(10, len(student_courses)))
        courses_for_student = random.sample(student_courses, num_courses)

        for course_num in courses_for_student:
            # У студента может быть 1-3 попытки сдачи
            num_attempts = random.randint(1, 3)

            for attempt in range(num_attempts):
                # Дата экзамена: с сентября по июнь
                month = random.choice([1, 6, 12])  # январь, июнь, декабрь
                day = random.randint(10, 29)
                exam_date = datetime(2024, month, day)

                # Оценка: зависит от попытки
                if attempt == 0:  # первая попытка
                    grade_weights = [0.05, 0.15, 0.2, 0.6]
                elif attempt == 1:  # вторая попытка
                    grade_weights = [0.1, 0.1, 0.3, 0.5]
                else:  # третья попытка
                    grade_weights = [0.1, 0.3, 0.2, 0.4]

                grade = random.choices([2, 3, 4, 5], weights=grade_weights)[0]
                grades.append(
                    {
                        "num": grade_counter,
                        "grade": grade,
                        "exam_date": exam_date,
                        "stud_num": student["stud_num"],
                        "course_num": course_num,
                    }
                )
                grade_counter += 1

    # Преобразуем в DataFrame
    specialities_df = pd.DataFrame(specialities, columns=["spec_num", "spec_title"])
    groups_df = pd.DataFrame(groups)
    students_df = pd.DataFrame(students)
    lecturers_df = pd.DataFrame(lecturers)
    courses_df = pd.DataFrame(courses)
    curriculum_df = pd.DataFrame(curriculum)
    grades_df = pd.DataFrame(grades)

    return (
        specialities_df,
        groups_df,
        students_df,
        lecturers_df,
        courses_df,
        curriculum_df,
        grades_df,
    )


def create_sql_insert_script(
    specialities_df,
    groups_df,
    students_df,
    lecturers_df,
    courses_df,
    curriculum_df,
    grades_df,
):
    """
    Создание SQL скрипта для вставки данных
    """
    sql_script = """-- Подключение к БД
CONNECT / AS SYSDBA;

-- Вставка специальностей
"""

    # Вставка специальностей
    for _, row in specialities_df.iterrows():
        sql_script += f"""MERGE INTO student.speciality s
USING DUAL ON (s.spec_num = {int(row["spec_num"])})
WHEN NOT MATCHED THEN
    INSERT (spec_num, spec_title)
    VALUES ({int(row["spec_num"])}, '{row["spec_title"].replace("'", "''")}');
"""

    sql_script += "\n-- Вставка групп\n"

    # Вставка групп
    for _, row in groups_df.iterrows():
        sql_script += f"""INSERT INTO student.study_group (group_num, spec_num)
    VALUES ('{row["group_num"]}', {int(row["spec_num"])});
"""

    sql_script += "\n-- Вставка студентов\n"

    # Вставка студентов
    for _, row in students_df.iterrows():
        sql_script += f"""INSERT INTO student.student (stud_num, last_name, first_name, patronymic, scholarship, group_num)
    VALUES ({int(row["stud_num"])}, '{row["last_name"].replace("'", "''")}', '{row["first_name"].replace("'", "''")}', 
            '{row["patronymic"].replace("'", "''")}', {float(row["scholarship"])}, '{row["group_num"]}');
"""

    sql_script += "\n-- Вставка преподавателей\n"

    # Вставка преподавателей
    for _, row in lecturers_df.iterrows():
        hire_date = row["hire_date"].strftime("%Y-%m-%d")
        manager = "NULL" if pd.isna(row["manager"]) else int(row["manager"])
        sql_script += f"""INSERT INTO student.lecturer (lect_num, last_name, first_name, patronymic, hire_date, phone_num, position, department, manager, salary)
    VALUES ({int(row["lect_num"])}, '{row["last_name"].replace("'", "''")}', '{row["first_name"].replace("'", "''")}', 
            '{row["patronymic"].replace("'", "''")}', TO_DATE('{hire_date}', 'YYYY-MM-DD'), '{row["phone_num"]}', 
            '{row["position"].replace("'", "''")}', '{row["department"]}', {manager}, {float(row["salary"])});
"""

    sql_script += "\n-- Вставка курсов\n"

    # Вставка курсов
    for _, row in courses_df.iterrows():
        lect_num = "NULL" if pd.isna(row["lect_num"]) else int(row["lect_num"])
        sql_script += f"""INSERT INTO student.course (course_num, title, lect_num, hours)
    VALUES ({int(row["course_num"])}, '{row["title"].replace("'", "''")}', {lect_num}, {int(row["hours"])});
"""

    sql_script += "\n-- Вставка учебного плана\n"

    # Вставка учебного плана
    for _, row in curriculum_df.iterrows():
        sql_script += f"""INSERT INTO student.curriculum (spec_num, course_num)
    VALUES ({int(row["spec_num"])}, {int(row["course_num"])});
"""

    sql_script += "\n-- Вставка оценок (используем sequence напрямую для скорости)\n"

    # Вставка оценок
    for _, row in grades_df.iterrows():
        exam_date = row["exam_date"].strftime("%Y-%m-%d")
        sql_script += f"""INSERT INTO student.grades (num, grade, exam_date, stud_num, course_num)
    VALUES (student.asc_num_1.nextval, {int(row["grade"])}, TO_DATE('{exam_date}', 'YYYY-MM-DD'), {int(row["stud_num"])}, {int(row["course_num"])});
"""

    sql_script += """\nCOMMIT;\n"""

    return sql_script


def calculate_group_statistics(groups_df, students_df, specialities_df, grades_df):
    """
    Расчет статистики по группам: круглые отличники и должники
    """
    # Найдем последнюю оценку по каждому курсу для каждого студента
    # Сначала отсортируем оценки по дате экзамена
    grades_df_sorted = grades_df.sort_values(
        ["stud_num", "course_num", "exam_date"], ascending=[True, True, False]
    )

    # Берем последнюю оценку (самую позднюю дату) для каждого студента по каждому курсу
    last_grades = (
        grades_df_sorted.groupby(["stud_num", "course_num"]).first().reset_index()
    )

    # Находим должников (у которых есть хотя бы одна двойка за последний экзамен)
    debtors = last_grades[last_grades["grade"] == 2]["stud_num"].unique()

    # Находим круглых отличников (у которых все последние оценки равны 5)
    # Группируем по студенту и проверяем минимальную оценку
    student_grades_summary = (
        last_grades.groupby("stud_num")
        .agg(
            min_grade=("grade", "min"),
            max_grade=("grade", "max"),
            count_courses=("course_num", "count"),
        )
        .reset_index()
    )

    # Круглый отличник: минимальная оценка = 5 и максимальная оценка = 5
    # (все оценки равны 5)
    excellent_students = student_grades_summary[
        (student_grades_summary["min_grade"] == 5)
        & (student_grades_summary["max_grade"] == 5)
    ]["stud_num"].unique()

    # Добавляем информацию о группе к студентам
    students_with_groups = students_df.merge(groups_df, on="group_num")

    # Добавляем информацию о специальности
    students_with_groups = students_with_groups.merge(specialities_df, on="spec_num")

    # Подсчитываем статистику по группам
    group_stats = []

    for group_num in sorted(groups_df["group_num"].unique()):
        # Студенты в группе
        group_students = students_with_groups[
            students_with_groups["group_num"] == group_num
        ]

        if len(group_students) == 0:
            continue

        # Специальность группы (берем первую, так как все студенты в группе одной специальности)
        spec_title = group_students.iloc[0]["spec_title"]

        # Количество студентов в группе
        total_students = len(group_students)

        # Круглые отличники в группе
        excellent_in_group = len(
            [s for s in group_students["stud_num"] if s in excellent_students]
        )

        # Должники в группе
        debtors_in_group = len([s for s in group_students["stud_num"] if s in debtors])

        group_stats.append(
            {
                "Группа": group_num,
                "Кол-во студентов": total_students,
                "Название специальности": spec_title,
                "Кол-во круглых отличников": excellent_in_group,
                "Кол-во должников": debtors_in_group,
            }
        )

    return pd.DataFrame(group_stats)


def main():
    output_dir = "./scripts"
    # Создаем директорию, если она не существует
    os.makedirs(output_dir, exist_ok=True)

    print("Генерация данных для схемы STUDENT...")

    # Генерация данных
    (
        specialities_df,
        groups_df,
        students_df,
        lecturers_df,
        courses_df,
        curriculum_df,
        grades_df,
    ) = generate_student_data()

    # Создание SQL скрипта
    sql_script = create_sql_insert_script(
        specialities_df,
        groups_df,
        students_df,
        lecturers_df,
        courses_df,
        curriculum_df,
        grades_df,
    )

    # Сохранение в файл
    output_file = f"{output_dir}/3_mock_data.sql"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(sql_script)

    # Статистика
    print("\n" + "=" * 60)
    print("СТАТИСТИКА СГЕНЕРИРОВАННЫХ ДАННЫХ")
    print("=" * 60)
    print(f"- Специальностей: {len(specialities_df)}")
    print(f"- Групп: {len(groups_df)}")
    print(f"- Студентов: {len(students_df)}")

    # Распределение по стипендии
    scholarship_stats = students_df["scholarship"].value_counts().sort_index()
    print("\nРаспределение стипендий:")
    for amount, count in scholarship_stats.items():
        print(
            f"  ${amount}: {count} студентов ({count / len(students_df) * 100:.1f}%)"
        )

    print(f"\n- Преподавателей: {len(lecturers_df)}")

    # Распределение по должностям
    position_stats = lecturers_df["position"].value_counts()
    print("\nРаспределение по должностям:")
    for position, count in position_stats.items():
        print(f"  {position}: {count} ({count / len(lecturers_df) * 100:.1f}%)")

    print(f"\n- Курсов: {len(courses_df)}")
    print(f"- Записей в учебном плане: {len(curriculum_df)}")
    print(f"- Оценок: {len(grades_df)}")

    # Среднее количество оценок на студента
    avg_grades_per_student = len(grades_df) / len(students_df)
    print(f"- Среднее количество оценок на студента: {avg_grades_per_student:.1f}")

    # Распределение оценок
    grade_distribution = grades_df["grade"].value_counts().sort_index()
    print("\nРаспределение оценок:")
    for grade, count in grade_distribution.items():
        print(f"  Оценка {grade}: {count} ({count / len(grades_df) * 100:.1f}%)")

    print("\n" + "=" * 60)
    print("СТАТИСТИКА ПО ГРУППАМ")
    print("=" * 60)

    # Расчет статистики по группам
    group_stats_df = calculate_group_statistics(
        groups_df, students_df, specialities_df, grades_df
    )

    # Выводим таблицу
    print(
        "\n{:<10} {:<15} {:<40} {:<25} {:<15}".format(
            "Группа",
            "Кол-во студентов",
            "Название специальности",
            "Кол-во круглых отличников",
            "Кол-во должников",
        )
    )
    print("-" * 105)

    for _, row in group_stats_df.iterrows():
        print(
            "{:<10} {:<15} {:<40} {:<25} {:<15}".format(
                row["Группа"],
                row["Кол-во студентов"],
                row["Название специальности"][:38] + "..."
                if len(row["Название специальности"]) > 38
                else row["Название специальности"],
                row["Кол-во круглых отличников"],
                row["Кол-во должников"],
            )
        )

    # Общая статистика
    total_excellent = group_stats_df["Кол-во круглых отличников"].sum()
    total_debtors = group_stats_df["Кол-во должников"].sum()
    total_students = group_stats_df["Кол-во студентов"].sum()

    print("\n" + "-" * 105)
    print(f"ИТОГО: {len(group_stats_df)} групп, {total_students} студентов")
    print(
        f"Всего круглых отличников: {total_excellent} ({total_excellent / total_students * 100:.1f}%)"
    )
    print(
        f"Всего должников: {total_debtors} ({total_debtors / total_students * 100:.1f}%)"
    )

    print(f"\nSQL скрипт сохранен в файл: {output_file}")


if __name__ == "__main__":
    main()

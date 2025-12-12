import pandas as pd
import random
import os
from datetime import datetime, timedelta
from faker import Faker

def generate_hr_data(num_employees=100, num_departments=10, employees_id_start=1, departments_id_start=1):
    """
    Генерация данных таблиц EMPLOYEES и DEPARTMENTS для схемы HR Oracle
    """
    fake = Faker('en_US')
    
    print("Генерация данных для схемы HR...")
    
    # Создаем набор имен, которые будут встречаться >= 3 раз (для тестирования запроса)
    common_names = [f"Name{i}" for i in range(1, 11)]
    
    # Генерация отделов
    departments = []
    dept_ids = list(range(departments_id_start, departments_id_start + num_departments))
    for dept_id in dept_ids:
        departments.append({
            'department_id': dept_id,
            'department_name': "Dep_" + str(dept_id),
            'manager_id': None  # Назначим позже
        })
    
    # Генерация сотрудников
    employees = []
    employee_ids = list(range(employees_id_start, employees_id_start + num_employees))
    
    # Определим, кто будет менеджерами отделов и руководителями сотрудников
    manager_candidates = random.sample(employee_ids, min(20, num_employees // 25)) # Максимум 20 менеджеров
    dept_manager_candidates = random.sample(manager_candidates, min(num_departments, len(manager_candidates)))
    
    # Назначаем менеджеров отделов
    dept_managers = {}
    for i, dept_id in enumerate(dept_ids):
        if i < len(dept_manager_candidates):
            dept_managers[dept_id] = dept_manager_candidates[i]
            # Обновляем departments
            for dept in departments:
                if dept['department_id'] == dept_id:
                    dept['manager_id'] = dept_manager_candidates[i]
    
    # Создаем сотрудников
    for i, emp_id in enumerate(employee_ids):
        if i < len(common_names) * 3:  # Первые N сотрудников получают имена из common_names
            name_idx = i % len(common_names)
            first_name = common_names[name_idx]
        else:  # Остальные получают случайные имена
            first_name = f"Name_{emp_id}"
        
        last_name = fake.last_name()
        email = f"{first_name.lower()}.{emp_id}@mail.ru"
        # Дата найма (случайная дата в последние 1-5 лет)
        hire_date = datetime.now() - timedelta(days=random.randint(365, 1825))
        standard_jobs = ["AD_PRES", "AD_VP", "AD_ASST", "FI_MGR", "FI_ACCOUNT",
            "AC_MGR", "AC_ACCOUNT", "SA_MAN", "SA_REP", "PU_MAN", "PU_CLERK",
            "ST_MAN", "ST_CLERK", "SH_CLERK", "IT_PROG", "MK_MAN", "MK_REP", "HR_REP",
            "PR_REP"
        ]
        job_id = random.choice(standard_jobs)
        random_salary = random.randint(20, 60) * 100  # Зарплата от 2000 до 6000 с шагом 100
        salary = random_salary if random.random() < 0.95 else None
        
        # Определяем менеджера (если сотрудник не является менеджером отдела)
        manager_id = None
        if emp_id not in dept_manager_candidates and random.random() < 0.8:  # 80% сотрудников имеют менеджера
            # Выбираем случайного менеджера из кандидатов
            available_managers = [m for m in manager_candidates if m != emp_id]
            if available_managers:
                manager_id = random.choice(available_managers)
        
        # Определяем отдел
        department_id = random.choice(dept_ids)
        
        employees.append({
            'employee_id': emp_id,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'hire_date': hire_date,
            'job_id': job_id,
            'salary': salary,
            'manager_id': manager_id,
            'department_id': department_id
        })
    
    return pd.DataFrame(employees), pd.DataFrame(departments)

def create_sql_insert_script(employees_df, departments_df):
    """
    Создание SQL скрипта для вставки данных в схему HR
    """
    sql_script = """-- Подключение к БД
CONNECT / as sysdba;

-- Очистка существующих данных (опционально)
-- TRUNCATE TABLE hr.employees;
-- TRUNCATE TABLE hr.departments;

-- Вставка отделов
"""
    # Добавляем отделы
    for _, row in departments_df.iterrows():
        sql_script += f"""INSERT INTO hr.departments (department_id, department_name, manager_id)
    VALUES ({int(row['department_id'])}, '{row['department_name'].replace("'", "''")}', NULL);
"""

    sql_script += "\n-- Вставка сотрудников\n"

    # Добавляем сотрудников
    for _, row in employees_df.iterrows():
        hire_date = row['hire_date'].strftime("%Y-%m-%d")
        department_id_str = f"{int(row['department_id'])}" if pd.notna(row['department_id']) else "NULL"
        salary = f"{int(row['salary'])}" if pd.notna(row['salary']) else "NULL"
        
        sql_script += f"""INSERT INTO hr.employees (
    employee_id, first_name, last_name, email, hire_date,
    job_id, salary, manager_id, department_id
) VALUES (
    {int(row['employee_id'])}, '{row['first_name'].replace("'", "''")}', '{row['last_name'].replace("'", "''")}', 
    '{row['email'].replace("'", "''")}', TO_DATE('{hire_date}', 'YYYY-MM-DD'),
    '{row['job_id']}', {salary}, NULL, {department_id_str}
);
"""
    sql_script += "\n-- Обновление менеджеров в таблице сотрудников\n"

    # Теперь обновляем manager_id для сотрудников
    for _, row in employees_df.iterrows():
        if pd.notna(row["manager_id"]):
            sql_script += f"""UPDATE hr.employees 
SET manager_id = {int(row["manager_id"])}
WHERE employee_id = {int(row["employee_id"])};
"""

    sql_script += "\n-- Обновление менеджеров в таблице отделов\n"

    # Обновляем manager_id для отделов
    for _, row in departments_df.iterrows():
        if pd.notna(row["manager_id"]):
            sql_script += f"""UPDATE hr.departments 
SET manager_id = {int(row["manager_id"])}
WHERE department_id = {int(row["department_id"])};
"""
    
    sql_script += "\nCOMMIT;\n"

    return sql_script

def main():
    output_dir = "./scripts"
    # Создаем директорию, если она не существует
    os.makedirs(output_dir, exist_ok=True)
    
    # Генерация данных
    employees_df, departments_df = generate_hr_data(
        num_employees=10000,
        num_departments=50,
        employees_id_start=300,
        departments_id_start=300
    )
    
    # Создание SQL скрипта
    sql_script = create_sql_insert_script(employees_df, departments_df)
    
    # Сохранение в файл
    with open(f'{output_dir}/2_mock_data.sql', 'w', encoding='utf-8') as f:
        f.write(sql_script)

        # Статистика
    print("\nСгенерировано данных:")
    print(f"- Сотрудников: {len(employees_df)}")
    print(f"- Отделов: {len(departments_df)}")

    # Анализ данных для проверки тестового запроса
    print("\nАнализ данных для тестового запроса:")

    # 1. Имена, встречающиеся >= 3 раз
    name_counts = employees_df["first_name"].value_counts()
    common_names = name_counts[name_counts >= 3].index.tolist()
    print(f"\n1. Имена, встречающиеся >= 3 раз: {common_names}")

    # 2. Менеджеры отделов (с именами)
    dept_manager_ids = (
        departments_df["manager_id"].dropna().unique().astype(int).tolist()
    )
    dept_managers_info = []
    for manager_id in dept_manager_ids:
        manager_info = employees_df[employees_df["employee_id"] == manager_id]
        if not manager_info.empty:
            name = f"{manager_info.iloc[0]['first_name']} {manager_info.iloc[0]['last_name']}"
            dept_managers_info.append(f"{name} (ID: {manager_id})")

    print("\n2. Менеджеры отделов:")
    for info in dept_managers_info:
        print(f"   - {info}")

    # 3. Руководители сотрудников (с именами)
    emp_manager_ids = employees_df["manager_id"].dropna().unique().astype(int).tolist()
    emp_managers_info = []
    for manager_id in emp_manager_ids:
        manager_info = employees_df[employees_df["employee_id"] == manager_id]
        if not manager_info.empty:
            name = f"{manager_info.iloc[0]['first_name']} {manager_info.iloc[0]['last_name']}"
            emp_managers_info.append(f"{name} (ID: {manager_id})")

    print("\n3. Руководители сотрудников:")
    for info in emp_managers_info:
        print(f"   - {info}")

    # 4. Все руководители (объединение)
    all_manager_ids = list(set(dept_manager_ids + emp_manager_ids))
    all_managers_info = []
    for manager_id in all_manager_ids:
        manager_info = employees_df[employees_df["employee_id"] == manager_id]
        if not manager_info.empty:
            name = f"{manager_info.iloc[0]['first_name']} {manager_info.iloc[0]['last_name']}"
            all_managers_info.append(f"{name} (ID: {manager_id})")

    print("\n4. Все руководители (и отделов и сотрудников):")
    for info in all_managers_info:
        print(f"   - {info}")

    # 5. Сотрудники с именами из common_names, которые НЕ являются руководителями
    potential_results = []
    for name in common_names:
        # Находим ID сотрудников с этим именем
        emp_ids_with_name = employees_df[employees_df["first_name"] == name][
            "employee_id"
        ].tolist()

        # Проверяем, есть ли среди них те, кто не является руководителем
        non_manager_ids = [
            emp_id for emp_id in emp_ids_with_name if emp_id not in all_manager_ids
        ]

        if non_manager_ids:
            # Получаем информацию о сотрудниках
            non_managers_info = []
            for emp_id in non_manager_ids:
                emp_info = employees_df[employees_df["employee_id"] == emp_id].iloc[0]
                non_managers_info.append(
                    f"{emp_info['first_name']} {emp_info['last_name']} (ID: {emp_id})"
                )

            potential_results.append(
                {
                    "name": name,
                    "count": len(non_manager_ids),
                    "employees": non_managers_info,
                }
            )

    print("\n5. Ожидаемый результат тестового запроса (имена сотрудников, встречающиеся >= 3 раз и не являющиеся руководителями):")
    if potential_results:
        for result in potential_results:
            print(f"   - {result['name']}: {result['count']} сотрудник(а/ов)")
            for emp_info in result["employees"]:
                print(f"     * {emp_info}")
    else:
        print("   Нет имен, соответствующих критериям")

    print(f"\nSQL скрипт сохранен в файл: {output_dir}/2_hr_mock_data.sql")


if __name__ == "__main__":
    main()

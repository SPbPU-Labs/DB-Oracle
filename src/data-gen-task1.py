import pandas as pd
import random
import os
from datetime import datetime, timedelta
from faker import Faker

def generate_customers_orders_data(num_customers=50, num_orders=200, customers_index_start=1, orders_index_start=1):
    """
    Генерация данных таблиц CUSTOMERS и ORDERS для схемы OE Oracle
    """
    fake = Faker('en_US')
    
    print("Генерация данных для схемы OE...")
    
    # Генерация клиентов
    # Id клиентов в исходной БД находятся в диапазоне [101, 999]
    customers = []
    for cust_id in range(customers_index_start, num_customers + customers_index_start):
        gender = 'M' if random.randint(0, 1000) % 2 == 0 else 'F'
        
        if gender == 'M':
            first_name = fake.first_name_male()
        else:
            first_name = fake.first_name_female()
        
        last_name = fake.last_name()
        
        customers.append({
            'customer_id': cust_id,
            'first_name': first_name,
            'last_name': last_name,
            'gender': gender
        })
    
    # Генерация заказов
    # Id заказов в исходной БД находятся в диапазоне [2482, 31999]
    orders = []
    start_date = datetime(2024, 1, 1)
    
    for order_id in range(orders_index_start, num_orders + orders_index_start):
        days_offset = random.randint(0, 30)
        order_date = start_date + timedelta(days=days_offset)
        
        customer_id = random.randint(customers_index_start, num_customers + customers_index_start - 1)
        
        orders.append({
            'order_id': order_id,
            'order_date': order_date,
            'customer_id': customer_id
        })
    
    # Добавляем специальные данные для тестовой даты 2024-06-15
    test_date = datetime(2025, 12, 15)
    customer_ids = list(range(customers_index_start, num_customers + customers_index_start))
    test_customers = random.sample(customer_ids, min(10, num_customers))  # 10 случайных клиентов
    
    for i, cust_id in enumerate(test_customers):
        orders.append({
            'order_id': i + 1,
            'order_date': test_date,
            'customer_id': cust_id
        })
    
        # Некоторые клиенты делают несколько заказов в один день
        if random.random() < 0.3:
            orders.append({
                'order_id': len(test_customers) + i + 1,
                'order_date': test_date,
                'customer_id': cust_id
            })
    
    return pd.DataFrame(customers), pd.DataFrame(orders)

def create_sql_insert_script(customers_df, orders_df):
    """
    Создание SQL скрипта для вставки данных
    """
    sql_script = """-- Подключение к БД
CONNECT / as sysdba;

-- Очистка существующих данных (опционально)
-- TRUNCATE TABLE oe.orders;
-- TRUNCATE TABLE oe.customers;

-- Вставка клиентов
"""

    # Добавляем клиентов
    for _, row in customers_df.iterrows():
        sql_script += f"""INSERT INTO oe.customers (customer_id, cust_first_name, cust_last_name, gender)
    VALUES ({int(row["customer_id"])}, '{row["first_name"].replace("'", "''")}', '{row["last_name"].replace("'", "''")}', '{row["gender"]}');
"""

    sql_script += "\n-- Вставка заказов\n"

    # Добавляем заказы с указанием конкретных полей
    for _, row in orders_df.iterrows():
        order_date = row["order_date"].strftime("%Y-%m-%d")
        sql_script += f"""INSERT INTO oe.orders (order_id, order_date, customer_id)
    VALUES ({int(row["order_id"])}, TO_DATE('{order_date}', 'YYYY-MM-DD'), {int(row["customer_id"])});
"""

    sql_script += "\nCOMMIT;\n"

    return sql_script

def main():
    output_dir = "./scripts"
    # Создаем директорию, если она не существует
    os.makedirs(output_dir, exist_ok=True)
    
    # Генерация данных
    customers_df, orders_df = generate_customers_orders_data(
        num_customers=45000,
        num_orders=5000,
        customers_index_start=1000,
        orders_index_start=32000
    )
    
    # Создание SQL скрипта
    sql_script = create_sql_insert_script(customers_df, orders_df)
    
    # Сохранение в файл
    with open(f'{output_dir}/1_mock_data.sql', 'w', encoding='utf-8') as f:
        f.write(sql_script)
    
    # Статистика
    print("\nСгенерировано данных:")
    print(f"- Клиентов: {len(customers_df)}")
    print(f"- Заказов: {len(orders_df)}")
    
    # Распределение по полу
    male_count = (customers_df['gender'] == 'M').sum()
    female_count = (customers_df['gender'] == 'F').sum()
    print(f"- Мужчин: {male_count} ({male_count/len(customers_df)*100:.1f}%)")
    print(f"- Женщин: {female_count} ({female_count/len(customers_df)*100:.1f}%)")
    
    # Проверка тестовой даты
    test_date = datetime(2025, 12, 15)
    test_orders = orders_df[orders_df["order_date"] == test_date]
    test_customers_id = test_orders['customer_id'].unique()
    
    print(f"\nДля тестовой даты {test_date.strftime('%Y-%m-%d')}:")
    print(f"- Всего заказов: {len(test_orders)}")
    print(f"- Уникальных клиентов: {len(test_customers_id)}")
    
    # Определяем пол клиентов на тестовую дату
    test_customers_df = customers_df[
        customers_df["customer_id"].isin(test_customers_id)
    ]
    male_test_count = (test_customers_df["gender"] == "M").sum()
    female_test_count = (test_customers_df["gender"] == "F").sum()
    
    if male_test_count + female_test_count > 0:
        print(f"- Мужчин: {male_test_count} ({male_test_count/(male_test_count+female_test_count)*100:.1f}%)")
        print(f"- Женщин: {female_test_count} ({female_test_count/(male_test_count+female_test_count)*100:.1f}%)")
    
    print(f"\nSQL скрипт сохранен в файл: {output_dir}/1_mock_data.sql")


if __name__ == "__main__":
    main()
    
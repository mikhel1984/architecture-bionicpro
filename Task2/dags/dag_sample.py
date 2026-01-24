from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.hooks.postgres_hook import PostgresHook
from datetime import datetime

# sudo chown -R 50000:50000 ./dags/sql

# Аргументы по умолчанию: владелец процесса и время отсчёта для задачи
default_args = {
    'owner': 'airflow',
    'start_date': datetime(2026, 1, 24),
}

# Функция для чтения данных и генерации SQL-запросов
def collect_data():
    hook = PostgresHook(postgres_conn_id='make_data_marts')
    results = hook.get_records(
        'SELECT u.username, s.id, t.val '
        'FROM users as u '
        'JOIN sensors as s on u.id = s.user_id '
        'JOIN telemetry as t on s.id = t.sensor_id;'
        )
    acc = []
    with open('dags/sql/insert_queries.sql', 'w') as f:
        for i, row in enumerate(results):
            txt = "INSERT INTO marts_table (id, username, sensor_id, val) VALUES ({}, '{}', {}, {});".format(i+1, *row)
            f.write(f"{txt}\n")

# Определяем DAG
with DAG('data_postgres_dag',
         default_args=default_args, #аргументы по умолчанию в начале скрипта
         schedule_interval="@hourly",
         catchup=False) as dag: #предотвращает повторное выполнение DAG для пропущенных расписаний.

    # Создаём таблицу в PostgreSQL
    create_table = PostgresOperator(
        task_id='create_table', #идентификатор задачи
        postgres_conn_id='make_data_marts',  # Название подключения
        sql="""
        DROP TABLE IF EXISTS marts_table;
        CREATE TABLE marts_table (
            id SERIAL PRIMARY KEY,
            username VARCHAR(100),
            sensor_id INTEGER,
            val INTEGER
        );
        """
    )
    #Опеределяем оператор для вставки данных
    generate_queries = PythonOperator(
        task_id='generate_insert_queries',
        python_callable=collect_data
    )

    #Запускаем выполнение оператора PostgresOperator
    run_insert_queries = PostgresOperator(
        task_id='run_insert_queries',
        postgres_conn_id='make_data_marts',  # Название подключения к PostgreSQL в Airflow UI
        sql='sql/insert_queries.sql'
    )
    create_table >> generate_queries >> run_insert_queries
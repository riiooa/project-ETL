from airflow import DAG
from datetime import datetime
import requests
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook


def extract_and_cleaning_data(ti):
    query = "Data Engineering"
    url = f"https://openlibrary.org/search.json?q={query.replace(' ', '+')}"

    response = requests.get(url)
    data = response.json()

    books = []

    for book in data.get('docs', [])[:10]:
        books.append({
            'title': book.get('title'),
            'author_name': book.get('author_name', [None])[0],
            'first_publish_year': book.get('first_publish_year')
        })

    if not books:
        raise ValueError("API tidak mengembalikan data buku")

    ti.xcom_push(key='book_data', value=books)


def insert_data(ti):
    books = ti.xcom_pull(key='book_data', task_ids='extract_cleaning_data')

    if not books:
        raise ValueError("Tidak ada data dari XCom")

    postgres_hook = PostgresHook(postgres_conn_id='books_connection')

    insert_query = """
        INSERT INTO books (title, author_name, first_publish_year)
        VALUES (%s, %s, %s)
        ON CONFLICT (title) DO NOTHING;
    """

    for book in books:
        postgres_hook.run(insert_query, parameters=(
            book['title'],
            book['author_name'],
            book['first_publish_year']
        ))


default_args = {
    'owner': 'rio',
    'start_date': datetime(2024, 1, 1),
    'retries': 0
}

dag = DAG(
    'dag_project_de_etl_v04',
    default_args=default_args,
    schedule_interval=None,
    catchup=False
)

task_1 = PythonOperator(
    task_id='extract_cleaning_data',
    python_callable=extract_and_cleaning_data,
    dag=dag
)

task_2 = PostgresOperator(
    task_id='create_table',
    postgres_conn_id='books_connection',
    sql='files/create_table.sql',
    dag=dag
)

task_3 = PythonOperator(
    task_id='insert_data',
    python_callable=insert_data,
    dag=dag
)

task_1 >> task_2 >> task_3

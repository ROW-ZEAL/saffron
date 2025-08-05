import schedule
import time
import psycopg2
from django.db import connection
from django.http import HttpResponse
from django.http import HttpRequest
from django.shortcuts import render
from datetime import date
import requests
from bs4 import BeautifulSoup
from dateutil.relativedelta import relativedelta

import datetime


def insert_contract_no():

    page = requests.get(
        "http://nepalstock.com/floorsheet")
    print(page.status_code)

    soup = BeautifulSoup(page.content, 'html.parser')
    table_tag = soup.find_all("table", {"class": "my-table"})[0]
    floorsheet_rows = table_tag.find_all("tr")
    no_of_records_fetched = len(floorsheet_rows) - 5
    print(no_of_records_fetched)

    contract_number = floorsheet_rows[2].find_all("td")[1].get_text()
    time_as_of_now = datetime.datetime.now()
    print(time_as_of_now)
    today_date = time_as_of_now.strftime("%Y-%m-%d")
    today_date_time = time_as_of_now.strftime("%H:%M:%S")

    record_to_entry = (
        today_date, today_date_time, contract_number)

    db_connection = None
    try:
        db_connection = psycopg2.connect(
            host="127.0.0.1",
            database="bbcheckmate",
            user="postgres",
            port=5432,
            password="jayhind",
        )
        db_connection.autocommit = True
        cursor = db_connection.cursor()
        record_insert_query = """INSERT INTO bb_contract_no_table
        (transaction_date, transaction_time, contract_no)
            VALUES(%s, %s, %s)"""

        cursor.execute(record_insert_query, record_to_entry)

        db_connection.commit
        db_connection.autocommit = True
        # close the communication with the PostgreSQL
        cursor.close()
        print('Row Inserted: ' + str(today_date) + '  ' + today_date_time)
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            # db_connection.close()

            print('Database connection closed.')


def job():
    insert_contract_no()


def bb_schduled_job():
    job()
    schedule.every(5).minutes.until("15:06:40").do(job)
    return schedule.CancelJob


schedule.clear()
schedule.every().day.at('11:05:30').do(bb_schduled_job)

while 1:
    n = schedule.idle_seconds()
    if n is None:
        print(n)
        # no more jobs
        break
    elif n > 0:
        print(n)
        # sleep exactly the right amount of time
        time.sleep(n)
    schedule.run_pending()

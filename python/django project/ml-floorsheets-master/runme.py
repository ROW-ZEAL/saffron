import os
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import psycopg2
from datetime import date
from bs4 import BeautifulSoup
from datetime import timedelta, date


def daterange(date1, date2):
    for n in range(int((date2 - date1).days)+1):
        yield date1 + timedelta(n)


def get_floorsheet_page(date_to_meroshare, date_to_db, transaction_day):
    print('------------------------')
    print(date_to_meroshare)
    print('------------------------')
    date_container = driver.find_element_by_id(
        'ctl00_ContentPlaceHolder1_txtFloorsheetDateFilter')
    date_container.clear()
    date_container.send_keys(date_to_meroshare)
    driver.find_element_by_id('ctl00_ContentPlaceHolder1_Panel1').click()
    driver.find_element_by_id(
        'ctl00_ContentPlaceHolder1_lbtnSearchFloorsheet').click()

    html1 = driver.page_source
    soup1 = BeautifulSoup(html1, features="html.parser")
    data_exits_tag = soup1.find_all(
        "div", {"id": "ctl00_ContentPlaceHolder1_divData"})

    if(len(data_exits_tag) > 0):
        # print(len(data_exits_tag))
        total_records_string = soup1.find_all("span", {"id":
                                                       'ctl00_ContentPlaceHolder1_PagerControl1_litRecords'})[0].get_text()
        splitted_list = total_records_string.split(': ')
        stripped_page_number = splitted_list[1].strip()
        # print(stripped_page_number)

        total_page_number = int(stripped_page_number[0:-1])

        insert_single_page(1, total_page_number, date_to_db, transaction_day)

        for i in range(total_page_number - 1):
            next_link = driver.find_element_by_link_text('Next')
            next_link.click()
            insert_single_page(i+2, total_page_number,
                               date_to_db, transaction_day)


def bulk_insert_data(list_of_records):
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

        floorsheets_insert_query = """INSERT INTO queen_floorsheets
        (contract_no, stock_symbol, buyer_broker, seller_broker, quantity, rate, amount, transaction_date, transaction_day)
             VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        cursor.executemany(floorsheets_insert_query, list_of_records)

        db_connection.commit
        db_connection.autocommit = True
        # close the communication with the PostgreSQL
        cursor.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            # db_connection.close()
            # print('Database connection closed.')
            pass


def insert_single_page(page_number=1, total_page_number=1, date_to_db='1988-01-01', transaction_day=0):
    html = driver.page_source
    soup = BeautifulSoup(html, features="html.parser")
    table_tag = soup.find_all("table", {"class": "sortable"})[0]
    floorsheet_rows = table_tag.find('tbody').find_all("tr")

    # print(len(floorsheet_rows))

    listOfRecords = []
    x = 0

    for row in floorsheet_rows:

        transaction_number = row.find_all("td")[1].get_text()

        symbol = row.find_all("td")[2].get_text().strip()
        buyer = row.find_all("td")[3].get_text().strip()
        seller = row.find_all("td")[4].get_text().strip()

        quantity = int(row.find_all("td")[5].get_text().replace(',', ''))
        rate = float(row.find_all("td")[6].get_text().replace(',', ''))
        amount = float(row.find_all("td")[7].get_text().replace(',', ''))

        floorsheets_record_to_entry = (
            transaction_number, symbol, buyer, seller, quantity, rate, amount, date_to_db, transaction_day)
        listOfRecords.append(floorsheets_record_to_entry)

    bulk_insert_data(list_of_records=listOfRecords)
    print('Inserted: ' + str(page_number) +
          ' of ' + str(total_page_number) + '....' + str(date_to_db))


def insert_into_trading_days(record):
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

        max_king_trading_days_query = """SELECT max(transaction_day) + 1 as max_transaction_day from king_trading_days"""
        cursor.execute(max_king_trading_days_query)
        result = cursor.fetchone()
        transaction_day = result[0]

        trading_days_insert_query = """INSERT INTO king_trading_days
        (transaction_date, transaction_day) VALUES(%s, %s)"""

        cursor.execute(trading_days_insert_query, (record, transaction_day))

        db_connection.commit
        db_connection.autocommit = True
        print('Date inserted: ' + str(record))
        cursor.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            # db_connection.close()
            # print('Database connection closed.')
            pass


def get_transaction_day(given_date):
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

        transaction_day_query = """SELECT transaction_day from king_trading_days where transaction_date = %s"""
        cursor.execute(transaction_day_query, (given_date,))
        result = cursor.fetchone()
        cursor.close()
        transaction_day = result[0]

        return transaction_day

    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            # db_connection.close()
            # print('Database connection closed.')
            pass


os.environ['PATH'] += r"E:\laxmankasula\python-laxman\python-projects\ml-floorsheets"

# date_to_meroshare = '01/01/2020'
# date_to_db = '2020-01-01'

start_dt = date(2022, 8, 14)
end_dt = date(2022, 8, 14)

# 0: Mon, 1: Tues, 2: Wed, 3: Thur, 4: Fri, 5: Sat, 6: Sun, 7: Mon
# weekdays = [4, 5]
weekdays = [5]
for dt in daterange(start_dt, end_dt):

    if dt.weekday() not in weekdays:
        driver = webdriver.Chrome()
        driver.command_executor._commands['SEND_COMMAND'] = (
            'POST', '/session/$sessionId/chromium/send_command'
        )
        driver.execute('SEND_COMMAND', dict(
            cmd='Network.clearBrowserCache', params={}))

        driver.get('https://merolagani.com/Floorsheet.aspx')
        driver.implicitly_wait(30)
        driver.set_page_load_timeout(3000)
        driver.set_script_timeout(3000)

        date_to_meroshare = dt.strftime("%m/%d/%Y")
        date_to_db = dt.strftime("%Y-%m-%d")
        this_transaction_day = get_transaction_day(date_to_db)

        get_floorsheet_page(
            date_to_meroshare=date_to_meroshare, date_to_db=date_to_db, transaction_day=this_transaction_day)
        # insert_into_trading_days(date_to_db)

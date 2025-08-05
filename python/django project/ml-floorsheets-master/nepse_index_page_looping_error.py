import os
from selenium import webdriver
from selenium.webdriver.support.select import Select
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import psycopg2
from datetime import date
from bs4 import BeautifulSoup
from datetime import timedelta, date
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC


def ss_get_index_history_page(start_date, end_date):
    print('------------------------')
    print(start_date)
    print(end_date)
    print('------------------------')

    # driver.find_element(
    #     By.CSS_SELECTOR, "span[aria-labelledby='select2-index-container']").click()
    driver.find_element(
        By.CLASS_NAME, "select2-selection__arrow").click()
    # driver.find_elements(
    #     By.XPATH, "// li[class='select2-results__option']")[4].click()

    liEle = driver.find_element(
        By.XPATH, "//ul[@id='select2-index-results']/li[13]").click()

    start_date_container = driver.find_element(By.ID, 'fromDate')
    start_date_container.clear()
    start_date_container.send_keys(start_date)
    driver.find_element(By.CLASS_NAME, 'heading-title').click()

    end_date_container = driver.find_element(By.ID, 'toDate')
    end_date_container.clear()
    end_date_container.send_keys(end_date)
    driver.find_element(By.CLASS_NAME, 'heading-title').click()

    # driver.find_element(By.CSS_SELECTOR,
    #                     "select[name='myTable_length']").click()

    # driver.find_element(By.XPATH,
    #                     "//label/select[@name='myTable_length']").click()

    # sel = Select(driver.find_element(By.XPATH,
    #                                  "//label/select[@name='myTable_length']"))

    # sel.select_by_value(50)

    # driver.implicitly_wait(100)
    driver.find_element(By.ID, 'btn_indxhis_submit').click()
    driver.implicitly_wait(200)

    # loading_hidden = driver.find_elements(By.CLASS_NAME, 'hidden')
    # print(len(loading_hidden))

    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR,
                                                                "select[name='myTable_length']"))).click()
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable(
        (By.XPATH, "//label/select[@name='myTable_length']/option[3]"))).click()

    driver.find_element(By.CLASS_NAME, 'heading-title').click()

    driver.implicitly_wait(100)

    myEles = driver.find_elements(
        By.XPATH, "//div[@id='myTable_paginate']/span/a")
    total_pages = len(myEles)
    last_page = len(myEles) - 1

    for i in range(total_pages):
        if(last_page >= 0):
            print('I: ---------------' + str(i))
            myEles[last_page].click()
            driver.implicitly_wait(1000)

            html1 = driver.page_source
            soup1 = BeautifulSoup(html1, features="html.parser")

            indices_history_div_tag = soup1.find_all(
                "table", {"id": "myTable"})

            print('-------------------------')
            print(len(indices_history_div_tag))
            print('-------------------------')

            nepse_index_rows = indices_history_div_tag[0].find(
                'tbody').find_all("tr")
            print('rows: ' + str(len(nepse_index_rows)))

            listOfRecords = []

            if(len(nepse_index_rows) > 0):

                for row in nepse_index_rows:

                    date = row.find_all("td")[8].get_text()
                    open = float(row.find_all("td")[
                                 1].get_text().replace(',', ''))
                    high = float(row.find_all("td")[
                                 2].get_text().replace(',', ''))
                    low = float(row.find_all("td")[
                                3].get_text().replace(',', ''))
                    close = float(row.find_all("td")[
                                  4].get_text().replace(',', ''))
                    turnovers = float(row.find_all(
                        "td")[7].get_text().replace(',', ''))

                    nepse_to_entry = (date, open, high, low, close, turnovers)
                    listOfRecords.append(nepse_to_entry)

                bulk_insert_data(list_of_records=listOfRecords)
                # print('Inserted')

            if(last_page != 0):
                last_page = last_page - 1
                print('lastpage: ---------------' + str(last_page))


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

        floorsheets_insert_query = """INSERT INTO bb_nepse_index_history
        (transaction_date, open_index, high_index, low_index, close_index, turnovers)
             VALUES(%s, %s, %s, %s, %s, %s)"""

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


os.environ['PATH'] += r"E:\laxmankasula\python-laxman\python-projects\ml-floorsheets"

start_dt = '2022-03-08'
end_dt = '2022-09-18'

driver = webdriver.Chrome()
driver.command_executor._commands['SEND_COMMAND'] = (
    'POST', '/session/$sessionId/chromium/send_command'
)
driver.execute('SEND_COMMAND', dict(
    cmd='Network.clearBrowserCache', params={}))

driver.get('https://www.sharesansar.com/index-history-data')
driver.implicitly_wait(300)

driver.set_page_load_timeout(3000)
driver.set_script_timeout(3000)

ss_get_index_history_page(start_date=start_dt, end_date=end_dt)

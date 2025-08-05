#!/usr/bin/env python3

import os

import psycopg2
import random
import time

from sqlalchemy.exc import IntegrityError

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException

import bs4
import logging
from datetime import date


logging.basicConfig(level=logging.INFO)


ss_mapping = {"Banking SubIndex": 1, "Development Bank Index": 4, "Finance Index": 6, "Hotels And Tourism": 3,
              "HydroPower Index": 5, "Investment": 13, "Life Insurance": 11, "Manufacturing And Processing": 8,
              "Microfinance Index": 10, "NEPSE Index": 101, "Non Life Insurance": 7, "Others Index": 9,
              "Trading Index": 2}

# ss_mapping = { "NEPSE Index": 101
#             }


def get_mapping():
    driver.find_element(
        By.CLASS_NAME, "select2-selection__arrow").click()

    sectorial_li_tags = driver.find_elements(
        By.XPATH, "//ul[@id='select2-index-results']/li")

    print(len(sectorial_li_tags))
    mapping_dict = []

    for idx, liTag in enumerate(sectorial_li_tags):
        current_sector = liTag.text.strip()
        if(current_sector in ss_mapping):
            print('-----------')
            print(idx)
            print(current_sector)
            print(ss_mapping[current_sector])
            mapping_dict.append(
                {"bb_sector_index": ss_mapping[current_sector], "sector_name": current_sector, "ss_index": idx+1})
    return mapping_dict


def get_sectorial_index_history(mapping):
    driver.find_element(
        By.CLASS_NAME, "select2-selection__arrow").click()

    sectorial_li_tags = driver.find_elements(
        By.XPATH, "//ul[@id='select2-index-results']/li")

    print(len(sectorial_li_tags))

    x_path_string = "//ul[@id='select2-index-results']/li[" + \
        str(mapping["ss_index"])+"]"

    print(x_path_string)

    liEle = driver.find_element(
        By.XPATH, x_path_string).click()

    driver.find_element(By.ID, 'btn_indxhis_submit').click()

    driver.implicitly_wait(300)
    time.sleep(5)

    html1 = driver.page_source
    soup1 = bs4.BeautifulSoup(html1, features="html.parser")

    indices_history_div_tag = soup1.find_all(
        "table", {"id": "myTable"})

    nepse_index_rows = indices_history_div_tag[0].find(
        'tbody').find_all("tr")
    print('rows: ' + str(len(nepse_index_rows)))

    row = nepse_index_rows[0]
    transaction_date = row.find_all("td")[8].get_text()
    open = float(row.find_all("td")[
        1].get_text().replace(',', ''))
    high = float(row.find_all("td")[
        2].get_text().replace(',', ''))
    low = float(row.find_all("td")[
                3].get_text().replace(',', ''))
    close = float(row.find_all("td")[
        4].get_text().replace(',', ''))
    index_change = float(row.find_all("td")[
        5].get_text().replace(',', ''))
    index_change_percent = float(row.find_all("td")[
        6].get_text().replace(',', ''))
    turnovers = float(row.find_all(
        "td")[7].get_text().replace(',', ''))

    nepse_to_entry = (get_max_id() + 1,  mapping["bb_sector_index"], transaction_date, open, high, low, close,
                      index_change, index_change_percent, turnovers)
    print(nepse_to_entry)

    listOfRecords = []
    listOfRecords.append(nepse_to_entry)
    bulk_insert_data(list_of_records=listOfRecords)


def get_max_id():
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

        max_id_query = """select max(id) as max_id from bb_index_history"""
        cursor.execute(max_id_query)
        max_id_query_result = cursor.fetchone()
        max_id = max_id_query_result[0]
        return max_id
        cursor.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            # db_connection.close()
            # print('Database connection closed.')
            pass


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

        floorsheets_insert_query = """INSERT INTO bb_index_history
        (id, sector_id, transaction_date, open_index, high_index, low_index, close_index, index_change, index_change_percent, turnovers)
             VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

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


class ElementHasCssClass(object):
    """An expectation for checking that an element has a particular css class.

    locator - used to find the element
    returns the WebElement once it has the particular css class
    """

    def __init__(self, locator, css_class):
        self.locator = locator
        self.css_class = css_class

    def __call__(self, driver):
        # Finding the referenced element
        element = driver.find_element(*self.locator)
        if self.css_class in element.get_attribute("class"):
            return element
        return False


headers = {
    'authority': 'www.sharesansar.com',
    'accept': 'application/json, text/plain, */*',
    'dnt': '1',
    'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.51 Safari/537.36',
    'sec-gpc': '1',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-mode': 'cors',
    'sec-fetch-dest': 'empty',
    'referer': 'https://www.sharesansar.com/index-history-data/',
    'accept-language': 'en-US,en;q=0.9',
}

zone = os.environ['TZ'] = 'Asia/Kathmandu'
# time.tzset()
today = time.strftime('%Y') + '-' + time.strftime('%m') + \
    '-' + time.strftime('%d')


USER_AGENT = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/85.0.4183.83 Safari/537.36 ",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.105 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "Mozilla/5.0 (iPad; CPU OS 9_3_5 like Mac OS X) AppleWebKit/601.1.46 (KHTML, like Gecko) Mobile/13G36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_4) AppleWebKit/605.1.15 (KHTML, like Gecko)",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/93.0.4577.63 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.77 Safari/537.36",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:88.0) Gecko/20100101 Firefox/88.0",
]

ua = random.choice(USER_AGENT)

options = webdriver.ChromeOptions()
options.add_argument("--headless");
options.add_argument(f"user-agent={ua}")
options.add_argument("--ignore-certificate-errors")
options.add_argument("--allow-running-insecure-content")
options.add_argument("--disable-extensions")
options.add_argument("--proxy-server='direct://'")
options.add_argument("--proxy-bypass-list=*")
options.add_argument("--start-maximized")
options.add_argument("--disable-gpu")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(options=options)
driver.get("https://www.sharesansar.com/index-history-data")


wait = WebDriverWait(driver, 10)

lookup_table_mapping = get_mapping()

print(lookup_table_mapping)
# first_element = lookup_table_mapping[0]
# lookup_table_mapping.pop(0)
# lookup_table_mapping.append(first_element)
# print(lookup_table_mapping)

for mapping in lookup_table_mapping:
    time.sleep(10)
    driver = webdriver.Chrome(options=options)
    driver.get("https://www.sharesansar.com/index-history-data")

    get_sectorial_index_history(mapping)


driver.quit()

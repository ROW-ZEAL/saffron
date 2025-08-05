#!/usr/bin/env python3

import os
from bs4 import BeautifulSoup

import psycopg2
import random
import time
import datetime as dt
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

ss_mapping = {"Banking SubIndex": 1, "Development Bank Index": 4, "Finance Index": 6, "Hotels And Tourism Index": 3,
              "HydroPower Index": 5, "Investment Index": 13, "Life Insurance": 11, "Manufacturing And Processing": 8,
              "Microfinance Index": 10, "Non Life Insurance": 7, "Others Index": 9,
              "Trading Index": 2}


def bulk_insert_data(list_of_records, is_nepse=1):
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

        if(is_nepse == 1):
            delete_record_query = """delete from live_subindex where sector_id = 101;"""
        else:
            delete_record_query = """delete from live_subindex where sector_id != 101;"""
        cursor.execute(delete_record_query)
        db_connection.commit

        subindex_insert_query = """INSERT INTO live_subindex
        (sector_id, close_index, index_change, index_change_percent)
            VALUES(%s, %s, %s, %s)
            ON CONFLICT DO NOTHING;
            """

        cursor.executemany(subindex_insert_query, list_of_records)

        db_connection.commit
        db_connection.autocommit = True
        cursor.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if db_connection is not None:
            print('Database connection closed.')

    return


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
    'authority': 'www.nepalstock.com',
    'accept': 'application/json, text/plain, */*',
    'dnt': '1',
    'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.51 Safari/537.36',
    'sec-gpc': '1',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-mode': 'cors',
    'sec-fetch-dest': 'empty',
    'referer': 'https://www.nepalstock.com/',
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
driver.get("https://www.nepalstock.com/")


wait = WebDriverWait(driver, 10)
# driver.implicitly_wait(30)

if(driver.execute_script("return (window.jQuery != null) && (jQuery.active === 0);")):
    print("ys")
    # with open('secti.txt', 'w', encoding='UTF-8') as f:
    #     # f.write(driver.page_source)
    #     f.close()

    driver.implicitly_wait(5)
    time.sleep(5)

    tabindex_div = wait.until(EC.presence_of_element_located(
        (By.ID, "index")
    )).get_attribute("innerHTML")
    print(tabindex_div)

    tabindex_div_code = BeautifulSoup(tabindex_div, 'html.parser')
    index_tr_list = tabindex_div_code.find_all(
        "tr")

    nepse_row = index_tr_list[1]

    nepse_close_index = float(nepse_row.find_all(
        "td")[1].get_text().strip().replace(',', ''))
    nepse_index_change = float(nepse_row.find_all(
        "td")[2].get_text().strip().replace(',', ''))
    nepse_index_change_percent = float(nepse_row.find_all(
        "td")[3].get_text().strip().replace(',', ''))

    live_nepse_index_list = []
    live_nepse_index = (
        101, nepse_close_index, nepse_index_change, nepse_index_change_percent)
    live_nepse_index_list.append(live_nepse_index)
    print(live_nepse_index)
    bulk_insert_data(list_of_records=live_nepse_index_list, is_nepse=1)

    index_more_div = wait.until(
        EC.presence_of_element_located((By.ID, "index__more"))
    )
    index_more_div.click()

    subindex_table = wait.until(EC.presence_of_element_located(
        (By.ID, "subindex")
    )).get_attribute("innerHTML")

    subindex_table_code = BeautifulSoup(subindex_table, 'html.parser')
    subindex_tr_list = subindex_table_code.find_all(
        "tr")

    print(len(subindex_tr_list))
    subindex_tr_list.pop(0)
    print(len(subindex_tr_list))
    listOfRecords = []

    for row in subindex_tr_list:

        subindex_name = row.find_all("td")[0].get_text().strip()

        close_index = row.find_all("td")[1].get_text().replace(',', '')
        index_change = float(row.find_all("td")[2].get_text().replace(',', ''))
        index_change_percent = float(row.find_all(
            "td")[3].get_text().replace(',', ''))
        if(subindex_name == 'Mutual Fund'):
            continue
        live_single_subindex = (
            ss_mapping[subindex_name], close_index, index_change, index_change_percent)

        listOfRecords.append(live_single_subindex)
    if(len(listOfRecords) > 0):
        bulk_insert_data(list_of_records=listOfRecords, is_nepse=2)


else:
    print('no')


driver.quit()

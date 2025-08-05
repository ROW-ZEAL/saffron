import pause
from datetime import datetime, date, time

import sys;
import os;
import numpy as np
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys



user_details = {"broker_no": 25}
refresh_time_list = {"hours": 14, "mins": 59, "secs": 10, "microsecs": 121212}
first_attempt_time_list = {"hours": 14, "mins": 59, "secs": 30, "microsecs": 108000}
close_time_list = {"hours": 15, "mins": 1, "secs": 47, "microsecs": 333333}


def get_driver():
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36"
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--no-sandbox")
    # chrome_options.add_argument(f"user-data-dir=datadir/{client_code}-{tms}")
    # if not settings.DEBUG or settings.DOCKER:
    #     chrome_options.add_argument("--headless")
        # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-capture")
    chrome_options.add_argument(f"user-agent={user_agent}")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # if not settings.DEBUG:
    #     chrome_options.add_argument("--remote-debugging-port=9222")
    driver = webdriver.Chrome(options=chrome_options)
    url = f"https://tms{user_details['broker_no']}.nepsetms.com.np/login"
    driver.get(url)
    return driver


def process_order(driver, symbol, quantity, price, buy_or_sell):
    print('order called')
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
    # symbol_select = driver.find_element(By.XPATH, '/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/typeahead-container/button[1]')
    # symbol_select.click()
    
    pause.seconds(0.6)
    
    symbol_field.send_keys(Keys.TAB)
    symbol_field.send_keys(Keys.RETURN)
    

    price_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[4]/input",
    )
    price_field.clear()
    max_price_range = float(price_field.get_attribute('max'))
    base_price = round(max_price_range / 1.02, 1)
    print('-------------------------')
    print(max_price_range)
    print(base_price)
    print('-------------------------')

    toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

    print(len(toasty_field))
    if(len(toasty_field) > 0):
            driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

    
    if(price >= base_price and price <= max_price_range):
        price_field.send_keys(price)
    
        quantity_field = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[3]/input",
        )
        quantity_field.clear()
        quantity_field.send_keys(quantity)
        
        toasty_field = driver.find_elements(
                By.ID,
                "toasty",
            )

        print(len(toasty_field))
        if(len(toasty_field) > 0):
                driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

        
        if buy_or_sell == "BUY":
            buy_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[3]",
            )
            buy_toggle.click()
        
        elif buy_or_sell == "SELL":
            sell_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[1]",
            )
            sell_toggle.click()
        
        execute_button = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[3]/div[2]/button[1]",
        )
        
        print("PROD mode. Execute button found, clicking execute button")
        # execute_button.click()
        
        return 'success'
    
    else:
        symbol_field.clear()
        return 'fail'



def start_the_process():
    driver = get_driver()

    this_day = date.today()
    t = time(refresh_time_list["hours"], refresh_time_list["mins"], refresh_time_list["secs"], refresh_time_list["microsecs"])
    refresh_time = datetime.combine(this_day, t)
    print(refresh_time)

    pause.until(refresh_time)
    driver.refresh()

    print('-----------------------------')

    
    t = time(first_attempt_time_list["hours"], first_attempt_time_list["mins"], first_attempt_time_list["secs"], first_attempt_time_list["microsecs"])
    first_attempt_time = datetime.combine(this_day, t)
    print(first_attempt_time)
    pause.until(first_attempt_time)

    pause.milliseconds(1)
    this_time = datetime.today().time()
    print(this_time)

    t = time(close_time_list["hours"], close_time_list["mins"], close_time_list["secs"], close_time_list["microsecs"])
    close_time = datetime.combine(this_day, t)
    print(close_time)

    while(close_time.time() > this_time):
        process_order(
                driver=driver,
                symbol='SDLBSL',
                quantity=550,
                price=897,
                buy_or_sell="SELL"
            )
        pause.milliseconds(10)
        this_time = datetime.today().time()
        

    pause.seconds(5)

    if driver:
        driver.close()


start_the_process()
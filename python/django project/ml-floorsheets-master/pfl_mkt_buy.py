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
refresh_time_list = {"hours": 14, "mins": 59, "secs": 35, "microsecs": 121212}
first_attempt_time_list = {"hours": 14, "mins": 59, "secs": 58, "microsecs": 108000}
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


def process_mkt_order(driver, symbol, quantity, buy_or_sell):
    print('order called')

    order_type_list = driver.find_elements(
            By.XPATH,
            "//div[@class='order__form--ordertype']/div")
        

    print(len(order_type_list))
    label_markup = order_type_list[1].find_element(By.CSS_SELECTOR, '.np__check')
    label_markup.click()
    # input_selector_text = label_markup.find_element(By.TAG_NAME, 'span').text
    # print(input_selector_text)
    
    
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
    
    pause.seconds(0.5)

    symbol_field.send_keys(Keys.TAB)
    
    try:
        quantity_field = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[3]/input",
        )
        print('...............')
       
        print('...............')
        quantity_field.clear()
        quantity_field.send_keys(quantity)
    except NoSuchElementException: 
        print("element not found") 


    
    if buy_or_sell == "BUY":
        toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

        print(len(toasty_field))
        if(len(toasty_field) > 0):
                driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

        
        try:
            buy_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[3]",
            )
            print('......buy found.........')
       
            print('...............')
            buy_toggle.click()
        except NoSuchElementException: 
            print("buy not found") 

    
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
    
    execute_button.click()
    

def start_the_process():
    
    # for client_code, details in to_json.items():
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
        process_mkt_order(
                driver=driver,
                symbol='PFL',
                quantity=10,
                buy_or_sell="BUY"
            )
        pause.milliseconds(500)
        this_time = datetime.today().time()
        print(this_time)
        
        

    pause.seconds(5)

    if driver:
        driver.close()


start_the_process()
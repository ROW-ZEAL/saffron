import pause
from datetime import datetime, date, time

import sys;
import os;
import numpy as np
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys

# manual_price: 1st priority. If ltp >= manual_price, then price = manual_price (10% price)
# yest_ltp: yesterday ltp of stock
# trx_perc: 2nd priority. If ltp < manual_price then if ltp >= trx_perc_price, then price = ltp (8%)
# min_order_perc_less_2: 3rd priority. If above fails, then if ltp >= perc_less_2_price, then price = max_price set from ltp (6%)
# if all fails: price = manual_price.
# input price must be between calc_ltp and max_price.

user_details = {"broker_no": 25}
order_details_list = {"symbol": "PFL", "quantity": 510, "manual_price": 700, 
                      "yest_ltp": 662, "trx_perc": 4, "min_order_perc_less_2": 2,  "buy_or_sell": "SELL"}


refresh_time_list = {"hours": 14, "mins": 57, "secs": 30, "microsecs": 121212}
first_attempt_time_list = {"hours": 14, "mins": 59, "secs": 11, "microsecs": 777777}
close_time_list = {"hours": 15, "mins": 1, "secs": 47, "microsecs": 333333}

def get_perc_price(perc_value):
    sell_price = order_details_list["yest_ltp"] + ((perc_value * order_details_list["yest_ltp"])/100)
    return round(sell_price, 1)

# trx_price = get_perc_price(order_details_list["trx_perc"]) - 1
# p2_price = get_perc_price(order_details_list["min_order_perc_less_2"]) - 1
# print(trx_price)
# print(p2_price)

# print(get_perc_price(2))
    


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



def process_order(driver, symbol, quantity, manual_price, trx_price, p2_price, buy_or_sell):
    print('========================================================')
    print('----Start Order---------')
    this_time = datetime.today().time()
    print("Start time: " + str(this_time))
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
    
    pause.seconds(0.6)
    
    symbol_field.send_keys(Keys.TAB)
    symbol_field.send_keys(Keys.RETURN)
    
    pause.seconds(0.1)
    order_info_div = driver.find_element(By.CLASS_NAME,
        "order__form")
    
    price_info_divs = order_info_div.find_elements(By.XPATH, ".//div[3]/div[1]/div")
    print(len(price_info_divs))
  
    
    low_price = float(price_info_divs[1].find_element(By.TAG_NAME, 'b').text.strip().replace(',', ''))
    print("Low price: " + str(low_price))
    high_price = float(price_info_divs[2].find_element(By.TAG_NAME, 'b').text.strip().replace(',', ''))
    print("High price: " + str(high_price))
    ltp_text_strip = price_info_divs[0].text.strip()
    ltp_price = float(ltp_text_strip.split('(')[0][3:].strip().replace(',', ''))
    print("Ltp: " + str(ltp_price))

    price_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[4]/input",
    )
    price_field.clear()
    max_price_range = float(price_field.get_attribute('max'))
    print("Max price: " + str(max_price_range))

    calculated_ltp_price = round(max_price_range / 1.02, 1)
    print("Calc. Ltp: " + str(calculated_ltp_price))

  
    toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

    if(len(toasty_field) > 0):
            driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

    input_price = 0.1

    
    if(ltp_price > 0):
        print('helre')
        if(ltp_price >= manual_price):
             input_price = manual_price
        elif(ltp_price >= trx_price):
             input_price = ltp_price
        elif(ltp_price > p2_price):
             if(max_price_range > 0):
                input_price = max_price_range
             else:
                  input_price = manual_price 
        else: 
             input_price = manual_price
    else:
         input_price = manual_price

    
    print("Input price is: " + str(input_price))

    
                  
    if(input_price >= calculated_ltp_price and input_price <= max_price_range):
        price_field.send_keys(input_price)
    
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
        execute_button.click()

        
        this_time = datetime.today().time()
        print("End time: " + str(this_time))
        print('----order finished---------')

        print('========================================================')
     
        return 'success'
    
    else:
        symbol_field.clear()
        return 'fail'



def start_the_process():
    driver = get_driver()

    this_day = date.today()
    t = time(refresh_time_list["hours"], refresh_time_list["mins"], refresh_time_list["secs"], refresh_time_list["microsecs"])
    refresh_time = datetime.combine(this_day, t)
    print("Refresh time:" + str(refresh_time))

    pause.until(refresh_time)
    driver.refresh()

    t = time(first_attempt_time_list["hours"], first_attempt_time_list["mins"], first_attempt_time_list["secs"], first_attempt_time_list["microsecs"])
    first_attempt_time = datetime.combine(this_day, t)
    print("First attempt time:" + str(first_attempt_time))

    pause.until(first_attempt_time)

    pause.milliseconds(1)
    this_time = datetime.today().time()
    print(this_time)

    t = time(close_time_list["hours"], close_time_list["mins"], close_time_list["secs"], close_time_list["microsecs"])
    close_time = datetime.combine(this_day, t)
 
    while(close_time.time() > this_time):
        
        process_order(
                driver=driver,
                symbol = order_details_list["symbol"],
                quantity = order_details_list["quantity"],
                manual_price = order_details_list["manual_price"],
                trx_price = get_perc_price(order_details_list["trx_perc"]) - 1,
                p2_price = get_perc_price(order_details_list["min_order_perc_less_2"]) - 1,
                buy_or_sell= order_details_list["buy_or_sell"]
            )
        pause.milliseconds(10)
 
    pause.seconds(5)

    if driver:
        driver.close()


start_the_process()
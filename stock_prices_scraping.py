import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
import re

REQUEST_HEADERS = {
    "user-agent": "Mozilla/5.0 \
            (Windows NT 10.0; Win64; x64) \
            AppleWebKit/537.36 (KHTML, like Gecko) \
            Chrome/84.0.4147.105 Safari/537.36"
}

STOCK_URLS = [
    "https://groww.in/us-stocks/nke",
    "https://groww.in/us-stocks/ko",
    "https://groww.in/us-stocks/msft",
    "https://groww.in/stocks/m-india-ltd",
    "https://groww.in/us-stocks/axp",
    "https://groww.in/us-stocks/amgn",
    "https://groww.in/us-stocks/aapl",
    "https://groww.in/us-stocks/ba",
    "https://groww.in/us-stocks/csco",
    "https://groww.in/us-stocks/gs",
    "https://groww.in/us-stocks/ibm",
    "https://groww.in/us-stocks/intc",
    "https://groww.in/us-stocks/jpm",
    "https://groww.in/us-stocks/mcd",
    "https://groww.in/us-stocks/crm",
    "https://groww.in/us-stocks/vz",
    "https://groww.in/us-stocks/v",
    "https://groww.in/us-stocks/wmt",
    "https://groww.in/us-stocks/dis",
]


def fetch_stock_info(stock_url):
    res = requests.get(stock_url)
    soup = BeautifulSoup(res.text, features="lxml")

    try:
        company = soup.find("h1", {"class": "usph14Head displaySmall"}).text
        price = soup.find("span", {"class": "uht141Pri contentPrimary displayBase"}).text
        change = extract_change_value(soup.find("div", {"class": "uht141Day bodyBaseHeavy contentNegative"}).text)
        volume = soup.find_all("td", { "class": "col l3 bodyLargeHeavy"})[2].text

    except Exception as e:
        print(f"Can't fetch info from {stock_url}\n{e}")
        return None

    time.sleep(10)
    return [company, price, change, volume]

def extract_change_value(plain_change):
    change_value = re.search(r'(\+|-)\d+\.\d+\(\d+.\d+\%\)', plain_change)
    return change_value.group()

def main():
    stocks_info_list = [fetch_stock_info(url) for url in STOCK_URLS]
    columns_names = ['Company', 'Price', 'Change', 'Volume']
    data = pd.DataFrame(stocks_info_list, columns=columns_names)
    print(data)
    

if __name__ == '__main__':
    main()

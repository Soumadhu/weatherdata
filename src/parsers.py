import pandas as pd
from bs4 import BeautifulSoup
 
def parse_table(html):
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table')
    df = pd.read_html(str(table))[0] if table else pd.DataFrame()
    return df 
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import logging

# Set up logging to always use the correct logs directory
log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs')
os.makedirs(log_dir, exist_ok=True)
log_path = os.path.join(log_dir, 'scraper.log')
logging.basicConfig(filename=log_path, level=logging.INFO)

from src.scraper import run_scraper
from src.exporter import export_data

def main():
    logging.info('Starting CPCB AQI Scraper')
    data = run_scraper()
    export_data(data, filename='../processed/cpcb_aqi_full.csv')
    logging.info('Scraping and export complete.')

if __name__ == "__main__":
    main() 
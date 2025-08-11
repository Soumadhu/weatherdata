from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time
try:
    from exporter import export_data
except ImportError:
    from cpcb_aqi_scraper.src.exporter import export_data

# --- Configuration ---
URL = "https://airquality.cpcb.gov.in/AQI_India/"
WAIT_TIME = 15  # seconds

# Correct dropdown IDs
STATE_ID = 'states'
CITY_ID = 'cities'
STATION_ID = 'stations'
DATE_ID = 'date'
TIME_ID = 'time'

# Resume from this point
resume_from = {
    'state': 'Manipur',
    'city': 'Imphal',
    'station': 'DM College of Science, Imphal - Manipur PCB',
    'date': '2023-01-01',
    'time': '00:00'
}
resumed = False

def get_options(dropdown_id, wait):
    dropdown = wait.until(EC.presence_of_element_located((By.ID, dropdown_id)))
    return [
        option.text
        for option in Select(dropdown).options
        if option.text.strip()
        and option.text.lower() not in [
            'select', '--select state--', '--select city--', '--select station--', '--select--', '--select time--'
        ]
        and option.is_enabled()
    ]

def select_option(dropdown_id, value, wait):
    dropdown = wait.until(EC.presence_of_element_located((By.ID, dropdown_id)))
    Select(dropdown).select_by_visible_text(value)

def check_captcha_or_dropdown(dropdown_id, wait):
    try:
        wait.until(EC.presence_of_element_located((By.ID, dropdown_id)))
        return False
    except Exception:
        print("CAPTCHA detected or dropdown not found! Please solve the Captcha in the browser and press Enter here to continue.")
        input()
        return True

def run_scraper():
    options = webdriver.ChromeOptions()
    # Use a fresh Chrome profile (no user-data-dir or profile-directory)
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    # Do NOT use headless mode so user can solve Captcha
    # options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, WAIT_TIME)
    driver.get(URL)
    # Fallback: force open the URL in case it doesn't load
    if driver.current_url == 'data:,' or driver.current_url == 'chrome://newtab/':
        driver.execute_script(f"window.open('{URL}', '_self');")
    print("Please solve the Captcha in the opened browser window. Press Enter here when done and the dropdowns are visible.")
    input()
    results = []
    try:
        states = get_options(STATE_ID, wait)
        print(f"States found: {states}")
        # Only process the resume state if specified
        if resume_from.get('state'):
            state_start_index = states.index(resume_from['state']) if resume_from['state'] in states else 0
            states = states[state_start_index:]
        resumed_city = False
        for state in states:
            if check_captcha_or_dropdown(STATE_ID, wait):
                states = get_options(STATE_ID, wait)
            select_option(STATE_ID, state, wait)
            time.sleep(2)
            cities = get_options(CITY_ID, wait)
            print(f"Cities for {state}: {cities}")
            # Only filter for resume city on the first state if specified and not yet resumed
            if resume_from.get('city') and not resumed_city and state == resume_from.get('state'):
                city_start_index = cities.index(resume_from['city']) if resume_from['city'] in cities else 0
                cities = cities[city_start_index:]
                resumed_city = True
            for city in cities:
                if check_captcha_or_dropdown(CITY_ID, wait):
                    cities = get_options(CITY_ID, wait)
                select_option(CITY_ID, city, wait)
                time.sleep(2)
                stations = get_options(STATION_ID, wait)
                print(f"Stations for {city}: {stations}")
                # Only filter for resume station on the first city if specified and not yet resumed
                resumed_station = False
                if resume_from.get('station') and not resumed_station and state == resume_from.get('state') and city == resume_from.get('city'):
                    station_start_index = stations.index(resume_from['station']) if resume_from['station'] in stations else 0
                    stations = stations[station_start_index:]
                    resumed_station = True
                for station in stations:
                    # Check for Captcha after each station selection
                    if check_captcha_or_dropdown(STATION_ID, wait):
                        stations = get_options(STATION_ID, wait)
                    select_option(STATION_ID, station, wait)
                    time.sleep(2)
                    # Always set the date to '2023-01-01' for every station
                    try:
                        date_icon = driver.find_element(By.CSS_SELECTOR, 'i.glyphicon.glyphicon-th')
                        date_icon.click()
                        time.sleep(1)
                    except Exception as e:
                        print(f"Could not click date picker icon: {e}")
                    date_picker = None
                    try:
                        date_picker = wait.until(EC.presence_of_element_located((By.ID, DATE_ID)))
                        print("Date picker found. Attempting to set date...")
                        for date_str in ['2023-01-01', '01/01/2023']:
                            try:
                                driver.execute_script("arguments[0].value = arguments[1];", date_picker, date_str)
                                driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", date_picker)
                                print(f"Tried setting date to {date_str}")
                                time.sleep(1)
                            except Exception as e:
                                print(f"Exception while setting date to {date_str}: {e}")
                        print("Date set. Proceeding to times...")
                    except Exception as e:
                        import os
                        from datetime import datetime
                        os.makedirs('debug_screenshots', exist_ok=True)
                        screenshot_path = f"debug_screenshots/date_picker_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        driver.save_screenshot(screenshot_path)
                        print(f"Exception while finding or setting date picker: {e}")
                        print(f"Screenshot saved to {screenshot_path}")
                        raise
                    dates = ['2023-01-01']
                    for date in dates:
                        times = [f"{h:02d}:00" for h in range(24)]
                        print(f"Times for {station} on {date}: {times}")
                        for time_val in times:
                            # Resume logic
                            global resumed
                            print(f"[DEBUG] Checking resume logic: state={state}, city={city}, station={station}, date={date}, time={time_val}, resumed={resumed}")
                            if not resumed:
                                date_match = (resume_from['date'] is None or date == resume_from['date'])
                                time_match = (resume_from['time'] is None or time_val >= resume_from['time'])
                                city_match = (resume_from['city'] is None or city == resume_from['city'])
                                station_match = (resume_from['station'] is None or station == resume_from['station'])
                                print(f"[DEBUG] date_match={date_match}, time_match={time_match}, city_match={city_match}, station_match={station_match}")
                                if (state == resume_from['state'] and city_match and station_match and date_match and time_match):
                                    resumed = True
                                    print(f"[DEBUG] RESUMED = True for {state}, {city}, {station}, {date}, {time_val}")
                                else:
                                    print(f"[DEBUG] SKIPPING {state}, {city}, {station}, {date}, {time_val}")
                                    continue
                            print(f"[DEBUG] Processing time {time_val} for {state}, {city}, {station}")
                            try:
                                time_input = wait.until(EC.presence_of_element_located((By.ID, TIME_ID)))
                                time_input.clear()
                                time_input.send_keys(time_val)
                                print(f"Set time to {time_val}")
                                time.sleep(8)  # Wait longer for the panel to update
                                # Extract pollutant summary table as displayed on the screen
                                pollutant_data = []
                                try:
                                    # Save page source before extraction for debugging
                                    import os
                                    from datetime import datetime
                                    os.makedirs('debug_screenshots', exist_ok=True)
                                    preextract_page_source_path = f"debug_screenshots/preextract_page_source_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                                    with open(preextract_page_source_path, 'w', encoding='utf-8') as f:
                                        f.write(driver.page_source)
                                    print(f"[DEBUG] Pre-extraction page source saved to {preextract_page_source_path}")
                                    time.sleep(5)  # Extra wait to ensure table is loaded
                                    table = driver.find_element(By.CSS_SELECTOR, "table.table.table-hover.table-condensed")
                                    print("[DEBUG] Data table found!")
                                    rows = table.find_elements(By.CSS_SELECTOR, "tr.metrics-row")
                                    print(f"[DEBUG] Number of rows found: {len(rows)}")
                                    if rows:
                                        print(f"[DEBUG] First row text: {rows[0].text}")
                                    for row in rows:
                                        pollutant = row.find_element(By.CSS_SELECTOR, "td.element-name").text.strip()
                                        avg = row.find_element(By.CSS_SELECTOR, "td.avg-value").text.strip()
                                        min_ = row.find_element(By.CSS_SELECTOR, "td.min-value").text.strip()
                                        max_ = row.find_element(By.CSS_SELECTOR, "td.max-value").text.strip()
                                        if pollutant and (avg or min_ or max_):
                                            pollutant_data.append({
                                                'state': state,
                                                'city': city,
                                                'station': station,
                                                'date': date,
                                                'time': time_val,
                                                'pollutant': pollutant,
                                                'avg': avg,
                                                'min': min_,
                                                'max': max_
                                            })
                                    if pollutant_data:
                                        print(f"State: {state}, City: {city}, Station: {station}, Date: {date}, Time: {time_val}")
                                        print(pollutant_data)
                                        print('---')
                                        results.extend(pollutant_data)
                                        export_data(pollutant_data, filename='../processed/cpcb_aqi_full.csv')
                                    else:
                                        print(f"[DEBUG] No pollutant data extracted for {state}, {city}, {station}, {date}, {time_val}")
                                except Exception as e:
                                    import os
                                    from datetime import datetime
                                    os.makedirs('debug_screenshots', exist_ok=True)
                                    print(f"[ERROR] Exception while extracting data for time {time_val}: {e}")
                                    
                                    # Try to save screenshot and page source, but handle session errors gracefully
                                    try:
                                        screenshot_path = f"debug_screenshots/data_extraction_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                                        driver.save_screenshot(screenshot_path)
                                        print(f"Screenshot saved to {screenshot_path}")
                                    except Exception as screenshot_error:
                                        print(f"Could not save screenshot: {screenshot_error}")
                                    
                                    try:
                                        page_source_path = f"debug_screenshots/page_source_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                                        with open(page_source_path, 'w', encoding='utf-8') as f:
                                            f.write(driver.page_source)
                                        print(f"[DEBUG] Page source saved to {page_source_path}")
                                    except Exception as page_source_error:
                                        print(f"Could not save page source: {page_source_error}")
                                    
                                    # Continue with next time instead of raising exception
                                    print(f"Continuing with next time slot...")
                                    continue
                            except Exception as e:
                                import os
                                from datetime import datetime
                                os.makedirs('debug_screenshots', exist_ok=True)
                                print(f"Exception while setting time to {time_val}: {e}")
                                
                                # Try to save screenshot, but handle session errors gracefully
                                try:
                                    screenshot_path = f"debug_screenshots/time_input_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                                    driver.save_screenshot(screenshot_path)
                                    print(f"Screenshot saved to {screenshot_path}")
                                except Exception as screenshot_error:
                                    print(f"Could not save screenshot: {screenshot_error}")
                                
                                # Continue with next time instead of raising exception
                                print(f"Continuing with next time slot...")
                                continue
                    # (No browser refresh here)
    finally:
        driver.quit()
    return results 

if __name__ == "__main__":
    run_scraper()

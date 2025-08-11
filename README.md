# CPCB AQI Data Scraper

A comprehensive web scraper for collecting Air Quality Index (AQI) data from the Central Pollution Control Board (CPCB) India website. This tool automatically extracts pollutant data for various cities and stations across India.

## 🌟 Features

- **Automated Data Collection**: Scrapes AQI data from CPCB's official website
- **Multi-Station Support**: Collects data from multiple monitoring stations across India
- **Resume Functionality**: Can resume scraping from any specific state, city, station, date, or time
- **Data Merging**: Automatically merges new data with existing datasets
- **Duplicate Removal**: Eliminates duplicate entries automatically
- **Error Handling**: Robust error handling with graceful fallbacks
- **Debug Support**: Comprehensive logging and screenshot capture for troubleshooting

## 📊 Data Collected

The scraper collects the following pollutant data for each station:
- **PM2.5**: Fine particulate matter (2.5 micrometers)
- **PM10**: Coarse particulate matter (10 micrometers)
- **NO2**: Nitrogen dioxide
- **NH3**: Ammonia
- **SO2**: Sulfur dioxide
- **CO**: Carbon monoxide
- **OZONE**: Ground-level ozone

Each data point includes:
- State, City, Station name
- Date and Time (hourly data)
- Average, Minimum, and Maximum values for each pollutant

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Google Chrome browser
- ChromeDriver (automatically managed)

### Setup
1. **Clone the repository**
   ```bash
   git clone <your-repository-url>
   cd cpcb_aqi_scraper
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Chrome installation**
   - Ensure Google Chrome is installed on your system
   - The scraper will automatically download and manage ChromeDriver

## 📖 Usage

### Basic Usage

1. **Run the scraper**
   ```bash
   python src/main.py
   ```

2. **Solve CAPTCHA**
   - A Chrome browser window will open
   - Solve any CAPTCHA that appears
   - Press Enter in the terminal when done

3. **Monitor progress**
   - The scraper will display real-time progress
   - Data is automatically saved to `processed/cpcb_aqi_full.csv`

### Resume from Specific Point

To resume scraping from a specific location, edit the `resume_from` configuration in `src/scraper.py`:

```python
resume_from = {
    'state': 'Maharashtra',
    'city': 'Mumbai',
    'station': 'Worli, Mumbai - MPCB',
    'date': '2023-01-01',
    'time': '00:00'
}
```

**Supported resume points:**
- Any state in India
- Any city within a state
- Any monitoring station within a city
- Specific date (currently set to 2023-01-01)
- Specific time (00:00 to 23:00)

### Example Resume Configurations

```python
# Resume from Maharashtra, Mumbai, specific station
resume_from = {
    'state': 'Maharashtra',
    'city': 'Mumbai',
    'station': 'Mulund West, Mumbai - MPCB',
    'date': '2023-01-01',
    'time': '00:00'
}

# Resume from Manipur, Imphal
resume_from = {
    'state': 'Manipur',
    'city': 'Imphal',
    'station': 'DM College of Science, Imphal - Manipur PCB',
    'date': '2023-01-01',
    'time': '00:00'
}
```

## 📁 Project Structure

```
cpcb_aqi_scraper/
├── src/                    # Source code
│   ├── main.py            # Main entry point
│   ├── scraper.py         # Core scraping logic
│   ├── exporter.py        # Data export and merging
│   ├── utils.py           # Utility functions
│   └── parsers.py         # Data parsing functions
├── config/                 # Configuration files
│   └── settings.yaml      # Application settings
├── processed/              # Output data directory
│   └── cpcb_aqi_full.csv # Main data file
├── debug_screenshots/      # Debug screenshots (not in repo)
├── logs/                   # Application logs (not in repo)
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔧 Configuration

### Scraper Settings (`src/scraper.py`)

- **WAIT_TIME**: Timeout for web elements (default: 15 seconds)
- **URL**: CPCB website URL
- **resume_from**: Resume configuration object

### Export Settings (`src/exporter.py`)

- **Default file path**: `../processed/cpcb_aqi_full.csv`
- **Data merging**: Automatic merging with existing data
- **Duplicate removal**: Automatic duplicate elimination

## 📊 Data Output

### File Format
- **Format**: CSV (Comma-Separated Values)
- **Encoding**: UTF-8
- **Location**: `processed/cpcb_aqi_full.csv`

### Data Schema
```csv
state,city,station,date,time,pollutant,avg,min,max
Maharashtra,Mumbai,"Worli, Mumbai - MPCB",2023-01-01,21:00,PM2.5,66,40,98
Maharashtra,Mumbai,"Worli, Mumbai - MPCB",2023-01-01,21:00,PM10,108,69,154
```

### Sample Data
```python
# Example data structure
{
    'state': 'Maharashtra',
    'city': 'Mumbai',
    'station': 'Worli, Mumbai - MPCB',
    'date': '2023-01-01',
    'time': '21:00',
    'pollutant': 'PM2.5',
    'avg': '66',
    'min': '40',
    'max': '98'
}
```

## 🛠️ Troubleshooting

### Common Issues

1. **CAPTCHA Detection**
   - The scraper will pause and wait for you to solve CAPTCHA
   - Press Enter in the terminal after solving

2. **Browser Session Errors**
   - The scraper automatically handles session errors
   - It will continue to the next time slot if one fails

3. **No Data Extracted**
   - Some stations may not have data for certain time periods
   - The scraper logs this and continues

### Debug Information

- **Screenshots**: Saved to `debug_screenshots/` folder
- **Page Sources**: HTML content saved for inspection
- **Logs**: Detailed logging in `logs/` directory

## 📈 Data Analysis

### Using the Data

The collected data can be used for:
- Air quality trend analysis
- Pollution pattern studies
- Environmental research
- Policy making support
- Public health studies

### Analysis Tools

- **Jupyter Notebooks**: See `notebooks/analysis.ipynb`
- **Pandas**: For data manipulation and analysis
- **Matplotlib/Seaborn**: For data visualization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

- This tool is for educational and research purposes
- Respect the CPCB website's terms of service
- Use responsibly and avoid overwhelming their servers
- The data belongs to CPCB and should be used in accordance with their policies

## 📞 Support

If you encounter issues or have questions:
1. Check the debug screenshots and logs
2. Review the configuration settings
3. Ensure Chrome browser is properly installed
4. Verify internet connectivity

## 🔄 Updates

- **v1.0**: Initial release with basic scraping functionality
- **v1.1**: Added resume functionality and error handling
- **v1.2**: Improved data merging and duplicate removal
- **v1.3**: Enhanced error handling and debug features

---

**Note**: This scraper is designed to work with the CPCB website structure as of 2023. If the website changes, updates may be required. 
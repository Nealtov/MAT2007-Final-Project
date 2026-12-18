# Violent Deaths at Prehistoric Archaeological Sites

This project analyses the rate of violent death as documented at a selection of archaeological sites from a variety of time periods and geographic locations.


## Research question:
How does the proportion of violent deaths recorded at prehistoric archaeological sites vary between chronological periods and geographical regions?

## Dataset
Source: https://ourworldindata.org/grapher/share-of-violent-deaths-prehistoric-archaeological-sites
File used: prehistoric_violence.csv

## What the script does
- Loads, cleans, and prepares data
- Formats data for use by program:
    - Identifies the violent death proportions
    - Extracts archaeological dates from the site labels
    - Converts BC/BCE, AD/CE and BP dates into numerical scale (BC = negative number, AD = postive number, BP = number-1950)
- Classifies data by chronological period using midpoint of site age ranges
    - Palaeolithic (Old Stone Age): older than 10,000 BC
    - Mesolithic (Middle Stone Age): 10,000 - 6,000 BC
    - Neolithic (New Stone Age): 6,000 - 3,000 BC
    - Bronze Age: 3,000 - 1,200 BC
    - Iron Age/Antiquity: 1,200 BC - 500 AD
    - Medieval: 500 AD onward

- Classifies archaeological sites into geographical regions
    - Asia
    - North America
    - Europe
    - Africa
- Calculates descriptive statistics (mean, median, std dev, min/max)
- Performs the Kruskal–Wallis statistical test
- Generates and saves graphs of data
    - Rate of violent death across time period
    - Sample size per chronological period
    - Rate of violent death by geographical region


## Output

├── figures/
│   ├── chronological_comparison.png
│   ├── regional_comparison.png
│   └── period_sample_sizes.png

├── results/
│   ├── cleaned_data.csv
│   ├── period_statistics.csv
│   ├── regional_statistics.csv
│   └── kruskal_wallis_results.csv


## How to run
Requirements:
- pandas: data loading, cleaning and manipulation.
- NumPy: numerical operations.
- Matplotlib: data visualisation.
- SciPy: statistical analysis.

python3 PrehistoricDeathsAnalysis.py
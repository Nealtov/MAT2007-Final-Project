

#Violent Deaths in Prehistoric Archaeological Sites

#Research question:
#How does the proportion of violent deaths recorded at prehistoric archaeological sites vary between chronological periods and geographical regions?


import re
import sys
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scipy.stats import kruskal #import Kruskal-Wallis test



# 1. CONFIGURATION
#-----------------
DATA_URL = (
    "https://ourworldindata.org/grapher/share-of-violent-deaths-prehistoric-archaeological-sites.csv" #Data source
)

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"
FIGURES_DIR = PROJECT_DIR / "figures"

for folder in [DATA_DIR, RESULTS_DIR, FIGURES_DIR]:
    folder.mkdir(parents=True, exist_ok=True)




# 2. DATASET
#-----------

def download_dataset():

    print("Loading local dataset...")

    DATA_FILE = DATA_DIR / "prehistoric_violence.csv"

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}\n"
            "Please download the CSV file and save it "
            "in the data folder as prehistoric_violence.csv."
        )

    df = pd.read_csv(DATA_FILE)


    print(f"Loaded {len(df)} observations.")

    return df




# 3. IDENTIFY THE VIOLENT DEATH COLUMN
#-------------------------------------

def identify_value_column(df):

    
    candidates = [
        col for col in df.columns
        if "violent" in col.lower()
        and (
            "share" in col.lower()
            or "death" in col.lower()
        )
    ]

    if not candidates:
        raise ValueError(
            "Could not identify the violent death column. "
            f"Available columns: {list(df.columns)}"
        )

    return candidates[0]



# 4. ARCHAEOLOGICAL DATES
#------------------------

#Convert the dates from BC/BCE and AD/CE to a continuous numerical timescale

def convert_number(value): #Convert date string into numerical value; commas and periods = thousands separators
    

    value = str(value).strip()

    value = value.replace(",", "")
    value = value.replace(".", "")

    return float(value)


def convert_to_calendar_year(value, era): #Convert dates into calendar years

#BC/BCE dates = negative numbers
#AD/CE dates = positive numbers
#BP (Before Present) = 1950 - date (BP is used in radiocarbon dating with the year 1950 as a baseline)

    number = convert_number(value)

    era = era.upper()

    if era in ["BCE", "BC"]:
        return -number

    elif era in ["CE", "AD"]:
        return number

    elif era == "BP":
        return 1950 - number

    else:
        raise ValueError(
            f"Unrecognised date format: {era}"
        )


def parse_archaeological_date(site_name): #Extract archaeological dates from site labels; makes sure dates are numerically consistent so they can be processed
   
    #start_year
    #end_year
    #midpoint_year
    

    text = str(site_name)

    text = (
        text.replace("–", "-")
        .replace("—", "-")
        .replace("−", "-")
    )

    text = text.replace(" to ", "-")

    number_pattern = r"\d[\d.,]*"
    era_pattern = r"BCE|BC|CE|AD|BP"

    #------------------------------------------------
    # Different era markers at both endpoints (e.g. 500 BCE - 500 CE)
    #------------------------------------------------

    pattern = (
        rf"({number_pattern})\s*({era_pattern})\s*-\s*"
        rf"({number_pattern})\s*({era_pattern})\b"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:

        a, era_a, b, era_b = match.groups()

        years = [
            convert_to_calendar_year(a, era_a),
            convert_to_calendar_year(b, era_b)
        ]

    else:

        #--------------------------------------------
        # Date range within one era (e.g. 10000-8000 BCE)
        #--------------------------------------------

        pattern = (
            rf"({number_pattern})\s*-\s*"
            rf"({number_pattern})\s*({era_pattern})\b"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            a, b, era = match.groups()

            years = [
                convert_to_calendar_year(a, era),
                convert_to_calendar_year(b, era)
            ]

        else:

            #----------------------------------------
            # Single archaeological dates
            #----------------------------------------

            matches = list(
                re.finditer(
                    rf"({number_pattern})\s*({era_pattern})\b",
                    text,
                    re.IGNORECASE
                )
            )

            if not matches:

                raise ValueError(
                    f"No date found in site label: {site_name}"
                )


            match = matches[-1]

            value, era = match.groups()

            years = [
                convert_to_calendar_year(value, era)
            ]

    #----------------------------------------
    # Calculate mid-point if range of dates
    #----------------------------------------

    start_year = min(years) 
    end_year = max(years)

    midpoint_year = (
        start_year + end_year
    ) / 2

    return (
        start_year,
        end_year,
        midpoint_year
    )


# 5. ASSIGN CHRONOLOGICAL CATEGORIES
#-----------------------------------

def assign_chronological_period(year): #Sort dates into a chronological category based on the age of the site

 #Palaeolithic (Old Stone Age): older than 10,000 BC
 #Mesolithic (Middle Stone Age): 10,000 - 6,000 BC
 #Neolithic (New Stone Age): 6,000 - 3,000 BC
 #Bronze Age: 3,000 - 1,200 BC
 #Iron Age: 1,200 BC - 500 AD
 #Medieval: 500 AD onwards


    if pd.isna(year):
        return "Unknown"

    if year < -10000:

        return "Palaeolithic"

    elif year < -6000:

        return "Mesolithic"

    elif year < -3000:

        return "Neolithic"

    elif year < -1200:

        return "Bronze Age"

    elif year < 500:

        return "Iron Age/Antiquity"

    else:

        return "Medieval"



# 6. ASSIGN GEOGRAPHICAL REGIONS
#-------------------------------

def identify_region(site_name): # Sort archaeological sites by approximate geographical regions

    name = str(site_name).lower()

    regions = {

        "North America": [
            "crow creek",
            "british columbia",
            "illinois",
            "california",
            "kentucky",
            "northeast plains",
            "south dakota"
        ],

        "Europe": [
            "ukraine",
            "vedbaek",
            "bogebakken",
            "denmark",
            "brittany",
            "france",
            "sweden",
            "skateholm",
            "volos"
        ],

        "Africa": [
            "nubia",
            "gobero",
            "algeria",
            "columnata",
            "calumnata",
            "niger"
        ],

        "Asia": [
            "sarai nahar rai",
            "india"
        ]
    }

    for region, keywords in regions.items():

        if any(keyword in name for keyword in keywords):

            return region

    return "Unclassified"



# 7. PREPARE AND CLEAN DATA
#--------------------------

def prepare_data(df):

    print("Preparing dataset...")

    value_column = identify_value_column(df)  #Select relevant columns

    data = df[
        ["Entity", value_column]
    ].copy()

    data.columns = [
        "site",
        "violent_death_share"
    ]

    

    data["violent_death_share"] = pd.to_numeric( # Convert outcome column to numeric values
        data["violent_death_share"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["violent_death_share"]
    ).copy()

   
    dates = []  #Extract archaeological dates


    for site in data["site"]:

        try:

            dates.append(
                parse_archaeological_date(site)
            )

        except ValueError:

            dates.append(
                (np.nan, np.nan, np.nan)
            )

    data[
        ["start_year", "end_year", "midpoint_year"]
    ] = pd.DataFrame(
        dates,
        index=data.index
    )

    

    data = data.dropna(  #Remove entries without a usable date
        subset=["midpoint_year"]
    ).copy()


    data["period"] = data["midpoint_year"].apply( #assign chronological period
        assign_chronological_period
    )


    data["region"] = data["site"].apply( #assign geographical region
        identify_region
    )

    #convert to percentage
    if (
        not data.empty
        and data["violent_death_share"].max() <= 1
    ):

        data["violent_death_share"] *= 100

    data = data[
        data["violent_death_share"].between(0, 100)
    ].copy()

    return data.reset_index(drop=True)



# 8. STATISTICS BY CHRONOLOGICAL PERIOD
# -------------------------------------

def calculate_period_statistics(data):

    print("Calculating chronological statistics...")

    period_order = [
        "Palaeolithic",
        "Mesolithic",
        "Neolithic",
        "Bronze Age",
        "Iron Age/Antiquity",
        "Medieval"
    ]

    statistics = (
        data.groupby("period")["violent_death_share"]
        .agg(
            count="count",
            mean="mean",
            median="median",
            std="std",
            minimum="min",
            maximum="max"
        )
        .reindex(period_order)
        .dropna(subset=["count"])
        .reset_index()
    )

    statistics.to_csv(
        RESULTS_DIR / "period_statistics.csv",
        index=False
    )

    return statistics



# 9. STATISTICS BY REGION
#------------------------

def calculate_regional_statistics(data):

    print("Calculating regional statistics...")

    statistics = (
        data.groupby("region")["violent_death_share"]
        .agg(
            count="count",
            mean="mean",
            median="median",
            std="std"
        )
        .reset_index()
        .sort_values("mean", ascending=False)
    )

    statistics.to_csv(
        RESULTS_DIR / "regional_statistics.csv",
        index=False
    )

    return statistics



# 10. KRUSKAL-WALLIS TEST
#------------------------

def perform_kruskal_wallis(data): # Statistical analysis: evaluate the difference in violent deaths according to chronological categories

    #Categories with fewer than 2 entries are excluded from the analysis
 
    print("Performing Kruskal-Wallis test...")

    groups = []

    included_periods = []

    period_order = [
        "Palaeolithic",
        "Mesolithic",
        "Neolithic",
        "Bronze Age",
        "Iron Age/Antiquity",
        "Medieval"
    ]

    for period in period_order:

        values = data.loc[
            data["period"] == period,
            "violent_death_share"
        ].dropna()

        if len(values) >= 2:

            groups.append(values.values)

            included_periods.append(period)

    if len(groups) < 2:

        print(
            "Not enough chronological groups with "
            "at least two observations each."
        )

        result = {
            "test": "Kruskal-Wallis",
            "groups_included": len(groups),
            "statistic": np.nan,
            "p_value": np.nan
        }

    else:

        statistic, p_value = kruskal(*groups)

        result = {
            "test": "Kruskal-Wallis",
            "groups_included": len(groups),
            "statistic": statistic,
            "p_value": p_value
        }

        print("\nKruskal-Wallis test")
        print("-------------------")
        print(f"Groups included: {len(groups)}")
        print(f"Test statistic: {statistic:.4f}")
        print(f"P-value: {p_value:.4f}")

        if p_value < 0.05:

            print(
                "The test indicates a difference between "
                "at least two chronological groups."
            )

        else:

            print(
                "The test does not provide sufficient evidence "
                "of differences between chronological groups."
            )

    pd.DataFrame([result]).to_csv(
        RESULTS_DIR / "kruskal_wallis_results.csv",
        index=False
    )

    return result



# 11. VISUALISATION (CHRONOLOGICAL):
#-----------------------------------


def plot_period_comparison(data):

    print("Generating chronological comparison plot...")

    period_order = [
        "Palaeolithic",
        "Mesolithic",
        "Neolithic",
        "Bronze Age",
        "Iron Age/Antiquity",
        "Medieval"
    ]

    period_data = [
        data.loc[
            data["period"] == period,
            "violent_death_share"
        ].dropna().values

        for period in period_order
    ]

    labels = [
        period for period, values
        in zip(period_order, period_data)
        if len(values) > 0
    ]

    plot_data = [
        values for values in period_data
        if len(values) > 0
    ]

    plt.figure(figsize=(12, 6))

    plt.boxplot(
        plot_data,
        tick_labels=labels,
        showmeans=True
    )

    plt.ylabel(
        "Violent deaths as a share of deaths (%)"
    )

    plt.xlabel(
        "Chronological period"
    )

    plt.title(
        "Violent Deaths Across Chronological Periods"
    )

    plt.xticks(
        rotation=25,
        ha="right"
    )

    plt.grid(
        axis="y",
        alpha=0.25
    )

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "chronological_comparison.png",
        dpi=300
    )

    plt.close()



# 12. VISUALISATION (GEOGRAPHICAL):
#----------------------------------

def plot_regional_comparison(regional_statistics):

    print("Generating geographical comparison plot...")

    regional = regional_statistics.sort_values("mean")

    labels = [
        f"{region} (n={count})"
        for region, count in zip(
            regional["region"],
            regional["count"]
        )
    ]

    plt.figure(figsize=(9, 5))

    plt.barh(
        labels,
        regional["mean"]
    )

    plt.xlabel(
        "Mean violent-death share (%)"
    )

    plt.ylabel(
        "Geographical region"
    )

    plt.title(
        "Mean Violent-Death Share by Region"
    )

    plt.grid(
        axis="x",
        alpha=0.25
    )

    plt.tight_layout()

    plt.savefig( #Save plot
        FIGURES_DIR / "regional_comparison.png",
        dpi=300
    )

    plt.close()



# 13. VISUALISATION (CHRONOLOGICAL PERIOD):
#------------------------------------------

def plot_period_counts(data):

    print("Generating chronological sample-size plot...")

    counts = data["period"].value_counts()

    period_order = [
        "Palaeolithic",
        "Mesolithic",
        "Neolithic",
        "Bronze Age",
        "Iron Age/Antiquity",
        "Medieval"
    ]

    counts = counts.reindex(
        period_order,
        fill_value=0
    )

    plt.figure(figsize=(10, 5))

    plt.bar(
        counts.index,
        counts.values
    )

    plt.ylabel(
        "Number of archaeological sites"
    )

    plt.xlabel(
        "Chronological period"
    )

    plt.title(
        "Number of Sites per Chronological Period"
    )

    plt.xticks(
        rotation=25,
        ha="right"
    )

    plt.grid(
        axis="y",
        alpha=0.25
    )

    plt.tight_layout()

    plt.savefig( #Save Plot
        FIGURES_DIR / "period_sample_sizes.png",
        dpi=300
    )

    plt.close()



# 14. EXECUTE FUNCTIONS
#----------------------

    #Execute and run previously defined functions

def main():

    print("\n")
    print("PREHISTORIC VIOLENCE ANALYSIS")
    print("============================")
    print("\n")

    

    raw_data = download_dataset()   #load dataset

    data = prepare_data(raw_data)  #Prepare/clean data

    if data.empty:

        raise ValueError(
            "No usable observations available"
        )

    data.to_csv(      #Save cleaned dataset
        RESULTS_DIR / "cleaned_data.csv",
        index=False
    )

    #Calculate descriptive statistics

    period_statistics = calculate_period_statistics(data)

    regional_statistics = calculate_regional_statistics(data)

    #Perform statistical test

    test_results = perform_kruskal_wallis(data)

    #Generate visualisations

    plot_period_comparison(data)

    plot_regional_comparison(regional_statistics)

    plot_period_counts(data)

    #Print final summary

    print("\n")
    print("ANALYSIS COMPLETED")
    print("==================")

    print(f"Number of sites analysed: {len(data)}")

    print("\nChronological statistics:")

    print(
        period_statistics.to_string(index=False)
    )

    print("\nStatistical test:")

    print(test_results)

    print("\nResults saved in:")
    print(RESULTS_DIR)

    print("\nFigures saved in:")
    print(FIGURES_DIR)


if __name__ == "__main__": #allows individual functions to be used selectievly

    try:
        main()

    except Exception as error:

        print(f"\nERROR: {error}", file=sys.stderr)

        sys.exit(1)

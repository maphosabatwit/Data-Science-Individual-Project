import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from rms.rms import calculate_rms



#   VIEW FUNCTION: SHOW CLEAN FIRST, OUTLIERS SECOND
def view_data(with_outliers_file, cleaned_file):
    # Load Cleaned Data 
    df_clean = pd.read_csv(cleaned_file)
    print(f"\nLoaded CLEANED data (No outliers): {cleaned_file}")
    print(df_clean.head())

    rms_relaxed, rms_clenched = calculate_rms(with_outliers_file)

    relaxed_clean = df_clean[df_clean["muscle_state"] == 0]["analog_reading"]
    clenched_clean = df_clean[df_clean["muscle_state"] == 1]["analog_reading"]

   
    #SCATTER PLOT — CLEANED
    plt.figure(figsize=(10, 6))
    plt.scatter(range(len(relaxed_clean)), relaxed_clean, color="blue", alpha=0.5, label="Relaxed (Clean)")
    plt.scatter(range(len(clenched_clean)), clenched_clean, color="red", alpha=0.5, label="Clenched (Clean)")

    plt.plot([0, len(df_clean)], [rms_relaxed, rms_relaxed], "b--", label="RMS Relaxed")
    plt.plot([0, len(df_clean)], [rms_clenched, rms_clenched], "r--", label="RMS Clenched")

    plt.title(f"Scatter Plot (No Outliers) — {cleaned_file}")
    plt.xlabel("Sample #")
    plt.ylabel("Analog Reading")
    plt.legend()
    plt.grid(True)
    plt.show()


    # Load RAW DATA (WITH OUTLIERS)
    df_raw = pd.read_csv(with_outliers_file)
    print(f"Loaded RAW data (With outliers): {with_outliers_file}")
    print(df_raw.head())

    relaxed_raw = df_raw[df_raw["muscle_state"] == 0]["analog_reading"]
    clenched_raw = df_raw[df_raw["muscle_state"] == 1]["analog_reading"]

    
    #SCATTER PLOT — RAW (WITH OUTLIERS)
    plt.figure(figsize=(10, 6))
    plt.scatter(range(len(relaxed_raw)), relaxed_raw, color="blue", alpha=0.5, label="Relaxed (Raw)")
    plt.scatter(range(len(clenched_raw)), clenched_raw, color="red", alpha=0.5, label="Clenched (Raw)")

    plt.plot([0, len(df_raw)], [rms_relaxed, rms_relaxed], "b--", label="RMS Relaxed")
    plt.plot([0, len(df_raw)], [rms_clenched, rms_clenched], "r--", label="RMS Clenched")

    plt.title(f"Scatter Plot (With Outliers) — {with_outliers_file}")
    plt.xlabel("Sample #")
    plt.ylabel("Analog Reading")
    plt.legend()
    plt.grid(True)
    plt.show()

    #BOX PLOT — CLEAN
    plt.figure(figsize=(8, 4))
    sns.boxplot(x="muscle_state", y="analog_reading", data=df_clean, palette="coolwarm")
    plt.xticks([0, 1], ["Relaxed", "Clenched"])
    plt.title(f"Boxplot (No Outliers) — {cleaned_file}")
    plt.show()

    #BOX PLOT — RAW
    plt.figure(figsize=(8, 4))
    sns.boxplot(x="muscle_state", y="analog_reading", data=df_raw, palette="coolwarm")
    plt.xticks([0, 1], ["Relaxed", "Clenched"])
    plt.title(f"Boxplot (With Outliers) — {with_outliers_file}")
    plt.show()

    #ROLLING AVERAGE — CLEAN
    window = 50
    df_clean["rolling_avg"] = df_clean["analog_reading"].rolling(window).mean()

    plt.figure(figsize=(10, 6))
    plt.plot(df_clean["analog_reading"], color="red", alpha=0.3, label="Raw (Clean)")
    plt.plot(df_clean["rolling_avg"], color="blue", label=f"Rolling Avg (Clean, window={window})")
    plt.title(f"Rolling Average (No Outliers) — {cleaned_file}")
    plt.xlabel("Sample #")
    plt.ylabel("Analog Reading")
    plt.legend()
    plt.grid(True)
    plt.show()

    #ROLLING AVERAGE
    df_raw["rolling_avg"] = df_raw["analog_reading"].rolling(window).mean()

    plt.figure(figsize=(10, 6))
    plt.plot(df_raw["analog_reading"], color="red", alpha=0.3, label="Raw (Outliers)")
    plt.plot(df_raw["rolling_avg"], color="blue", label=f"Rolling Avg (Raw, window={window})")
    plt.title(f"Rolling Average (With Outliers) — {with_outliers_file}")
    plt.xlabel("Sample #")
    plt.ylabel("Analog Reading")
    plt.legend()
    plt.grid(True)
    plt.show()


def main():
    print("Which dataset would you like to view?\n")
    print("1. Busang")
    print("2. Jared")
    print("3. Summer")
    print("4. Tobi")

    choice = input("Enter your selection: ")

    with_outliers = [
    "data/busang_cleaned.csv",
    "data/jared.csv",
    "data/summer.csv",
    "data/tobi.csv"
    ]

    without_outliers = [
    "data/busang_outliersRemoved.csv",
    "data/jared_outliersRemoved.csv",
    "data/summer_outliersRemoved.csv",
    "data/tobi_outliersRemoved.csv"
    ]


    index = int(choice) - 1

    if 0 <= index < len(with_outliers):
        view_data(with_outliers[index], without_outliers[index])
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()

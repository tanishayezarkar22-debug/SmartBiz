import pandas as pd


def clean_dataset(df):

    df = df.copy()

    # Remove completely empty rows
    df = df.dropna(how="all")

    # Remove completely empty columns
    df = df.dropna(axis=1, how="all")

    # Remove duplicate records
    duplicates = df.duplicated().sum()
    df = df.drop_duplicates()

    # Identify missing values
    missing_values = df.isnull().sum()

    # Dataset cleaning report
    report = {
        "Duplicates Removed": int(duplicates),
        "Remaining Rows": len(df),
        "Remaining Columns": len(df.columns),
        "Missing Values": int(df.isnull().sum().sum())
    }

    return df, report
"""
Week 2 - Sales Data Analysis Using Python
Run: python main.py

Features:
1. Load one CSV or combine all CSV files in the data/ folder
2. Clean data (duplicates, dates, missing values, invalid numbers)
3. Calculate sales revenue
4. Analyze monthly sales, top-selling products, and sales by city
5. Display charts using Matplotlib
6. Export cleaned data and analysis reports
"""

from pathlib import Path
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

REQUIRED_COLUMNS = ["Order ID", "Date", "Product", "Quantity", "Unit Price", "City"]


def normalize_columns(df):
    """Make common column-name variations match the expected names."""
    aliases = {
        "orderid": "Order ID", "order_id": "Order ID", "order": "Order ID",
        "date": "Date", "orderdate": "Date", "order_date": "Date",
        "product": "Product", "productname": "Product", "product_name": "Product",
        "quantity": "Quantity", "qty": "Quantity",
        "unitprice": "Unit Price", "unit_price": "Unit Price",
        "price": "Unit Price", "city": "City", "location": "City"
    }
    rename = {}
    for col in df.columns:
        key = str(col).strip().lower().replace(" ", "").replace("-", "")
        rename[col] = aliases.get(key, str(col).strip())
    return df.rename(columns=rename)


def load_csv_files():
    """Load all CSV files from data/. If only one exists, load that file."""
    files = sorted(DATA_DIR.glob("*.csv"))
    if not files:
        print("\nNo CSV files found in the data folder.")
        print("Place your sales CSV file inside the 'data' folder and try again.")
        return None

    frames = []
    for file in files:
        try:
            frame = pd.read_csv(file)
            frame = normalize_columns(frame)
            frames.append(frame)
            print(f"Loaded: {file.name} ({len(frame)} rows)")
        except Exception as error:
            print(f"Could not read {file.name}: {error}")

    if not frames:
        return None

    combined = pd.concat(frames, ignore_index=True, sort=False)
    return combined


def clean_sales_data(raw):
    """Clean raw sales data and create a Revenue column."""
    df = normalize_columns(raw.copy())

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing_columns) +
            "\nRequired columns are: " + ", ".join(REQUIRED_COLUMNS)
        )

    original_count = len(df)
    df = df[REQUIRED_COLUMNS].copy()

    # Remove fully duplicated records.
    df = df.drop_duplicates()

    # Convert data types safely.
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=False)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Unit Price"] = pd.to_numeric(df["Unit Price"], errors="coerce")

    # A row without a valid date cannot be included in time-based analysis.
    df = df.dropna(subset=["Date"])

    # Fill missing text fields.
    for col in ["Order ID", "Product", "City"]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()
        df.loc[df[col] == "", col] = "Unknown"

    # Remove invalid negative values. Fill remaining missing numeric values.
    df.loc[df["Quantity"] < 0, "Quantity"] = np.nan
    df.loc[df["Unit Price"] < 0, "Unit Price"] = np.nan

    quantity_median = df["Quantity"].median()
    price_median = df["Unit Price"].median()
    df["Quantity"] = df["Quantity"].fillna(quantity_median if pd.notna(quantity_median) else 1)
    df["Unit Price"] = df["Unit Price"].fillna(price_median if pd.notna(price_median) else 0)

    df["Quantity"] = df["Quantity"].round().astype(int)
    df["Revenue"] = (df["Quantity"] * df["Unit Price"]).round(2)
    df = df.sort_values("Date").reset_index(drop=True)

    removed = original_count - len(df)
    print(f"\nData cleaning completed. Original rows: {original_count}")
    print(f"Rows removed (duplicates/invalid dates): {removed}")
    print(f"Clean rows available for analysis: {len(df)}")
    return df


def print_overview(df):
    print("\n========== SALES OVERVIEW ==========")
    print(f"Total orders/records : {len(df)}")
    print(f"Total quantity sold  : {df['Quantity'].sum():,}")
    print(f"Total revenue        : {df['Revenue'].sum():,.2f}")
    print(f"Average order value  : {df['Revenue'].mean():,.2f}")
    print(f"Number of products   : {df['Product'].nunique()}")
    print(f"Number of cities     : {df['City'].nunique()}")
    print(f"Date range           : {df['Date'].min().date()} to {df['Date'].max().date()}")
    print("====================================")


def monthly_sales(df):
    result = (
        df.assign(Month=df["Date"].dt.to_period("M").astype(str))
          .groupby("Month", as_index=False)["Revenue"].sum()
          .sort_values("Month")
    )
    print("\n========== MONTHLY SALES ==========")
    print(result.to_string(index=False))
    if not result.empty:
        best = result.loc[result["Revenue"].idxmax()]
        print(f"\nBest sales month: {best['Month']} ({best['Revenue']:,.2f})")
    return result


def top_products(df, limit=5):
    result = (
        df.groupby("Product", as_index=False)
          .agg(Total_Quantity=("Quantity", "sum"), Total_Revenue=("Revenue", "sum"))
          .sort_values(["Total_Quantity", "Total_Revenue"], ascending=False)
          .head(limit)
    )
    print("\n========== TOP-SELLING PRODUCTS ==========")
    print(result.to_string(index=False))
    return result


def city_sales(df):
    result = (
        df.groupby("City", as_index=False)
          .agg(Total_Orders=("Order ID", "count"), Total_Revenue=("Revenue", "sum"))
          .sort_values("Total_Revenue", ascending=False)
    )
    print("\n========== SALES BY CITY ==========")
    print(result.to_string(index=False))
    if not result.empty:
        best = result.iloc[0]
        print(f"\nHighest-revenue city: {best['City']} ({best['Total_Revenue']:,.2f})")
    return result


def create_charts(df):
    monthly = df.assign(Month=df["Date"].dt.to_period("M").astype(str)).groupby("Month")["Revenue"].sum()
    products = df.groupby("Product")["Quantity"].sum().sort_values(ascending=False).head(10)
    cities = df.groupby("City")["Revenue"].sum().sort_values(ascending=False)

    # Monthly sales chart
    plt.figure(figsize=(10, 5))
    monthly.plot(kind="line", marker="o")
    plt.title("Monthly Sales Revenue")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "monthly_sales.png")
    plt.show()
    plt.close()

    # Top products chart
    plt.figure(figsize=(10, 5))
    products.sort_values().plot(kind="barh")
    plt.title("Top 10 Products by Quantity Sold")
    plt.xlabel("Quantity Sold")
    plt.ylabel("Product")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "top_products.png")
    plt.show()
    plt.close()

    # City sales chart
    plt.figure(figsize=(10, 5))
    cities.plot(kind="bar", rot=30)
    plt.title("Sales Revenue by City")
    plt.xlabel("City")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "sales_by_city.png")
    plt.show()
    plt.close()

    print(f"\nCharts displayed and saved in: {OUTPUT_DIR}")


def export_reports(df):
    df.to_csv(OUTPUT_DIR / "cleaned_sales_data.csv", index=False)
    monthly = df.assign(Month=df["Date"].dt.to_period("M").astype(str)).groupby("Month", as_index=False)["Revenue"].sum()
    products = df.groupby("Product", as_index=False).agg(
        Total_Quantity=("Quantity", "sum"), Total_Revenue=("Revenue", "sum")
    ).sort_values("Total_Quantity", ascending=False)
    cities = df.groupby("City", as_index=False).agg(
        Total_Orders=("Order ID", "count"), Total_Revenue=("Revenue", "sum")
    ).sort_values("Total_Revenue", ascending=False)

    monthly.to_csv(OUTPUT_DIR / "monthly_sales_report.csv", index=False)
    products.to_csv(OUTPUT_DIR / "product_sales_report.csv", index=False)
    cities.to_csv(OUTPUT_DIR / "city_sales_report.csv", index=False)
    print(f"\nReports exported successfully to: {OUTPUT_DIR}")


def show_menu():
    print("\n========== SALES DATA ANALYSIS ==========")
    print("1. Sales overview")
    print("2. Monthly sales analysis")
    print("3. Top-selling products")
    print("4. Sales by city")
    print("5. Display all charts")
    print("6. Export cleaned data and reports")
    print("7. Run complete analysis (all features)")
    print("0. Exit")


def main():
    print("WEEK 2 - SALES DATA ANALYSIS USING PYTHON")
    raw = load_csv_files()
    if raw is None:
        return

    try:
        sales = clean_sales_data(raw)
    except ValueError as error:
        print(f"\nData format error:\n{error}")
        return

    while True:
        show_menu()
        choice = input("\nEnter your choice (0-7): ").strip()

        if choice == "1":
            print_overview(sales)
        elif choice == "2":
            monthly_sales(sales)
        elif choice == "3":
            top_products(sales)
        elif choice == "4":
            city_sales(sales)
        elif choice == "5":
            create_charts(sales)
        elif choice == "6":
            export_reports(sales)
        elif choice == "7":
            print_overview(sales)
            monthly_sales(sales)
            top_products(sales)
            city_sales(sales)
            create_charts(sales)
            export_reports(sales)
            print("\nComplete sales analysis finished successfully.")
        elif choice == "0":
            print("\nThank you for using Sales Data Analysis!")
            break
        else:
            print("\nInvalid choice. Please enter a number from 0 to 7.")


if __name__ == "__main__":
    main()

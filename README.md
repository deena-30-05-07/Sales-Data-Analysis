# Week 2 — Sales Data Analysis Using Python

## Project overview
This project analyzes sales records using Python, Pandas, NumPy, and Matplotlib.

## Features
- Loads and combines every `.csv` file placed in the `data` folder.
- Cleans duplicate rows, invalid dates, missing text values, and missing/invalid numeric values.
- Calculates revenue (`Quantity × Unit Price`).
- Shows an overall sales summary.
- Analyzes monthly revenue, top-selling products, and sales by city.
- Creates three charts: monthly sales, top products, and sales by city.
- Exports cleaned data and CSV reports into `outputs`.

## Requirements
- Python 3.10 or later
- VS Code (recommended) or another Python editor

## Setup in VS Code (Windows)
1. Extract the project ZIP.
2. Open the extracted `Sales_Data_Analysis_Week2` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Install the libraries:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Run the program:

   ```bash
   python main.py
   ```

6. Enter a menu number. Choose `7` to run the complete analysis.

## CSV format
Put your CSV file(s) inside the `data` folder. The required columns are:

`Order ID, Date, Product, Quantity, Unit Price, City`

The program combines all CSV files in that folder. Use the same column structure for every file. Common variations such as `order_id`, `qty`, and `unit_price` are also recognized.

## Output files
The `outputs` folder is created automatically when needed:
- `cleaned_sales_data.csv`
- `monthly_sales_report.csv`
- `product_sales_report.csv`
- `city_sales_report.csv`
- `monthly_sales.png`
- `top_products.png`
- `sales_by_city.png`

## Notes
The included `data/sales_data.csv` is a sample dataset so you can run and test the project immediately. Replace it with your own dataset when available, keeping the required columns.

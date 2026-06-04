# E-Commerce Sales Analytics Dashboard

A portfolio-quality data analysis project for e-commerce sales performance across products, categories, regions, payment methods, and customer segments.

The project includes raw data, cleaned data, a Jupyter analysis notebook, saved visualizations, a PDF report, and a multipage Streamlit dashboard.

## Dataset Description

The project first attempts to download a public online retail dataset. If that download is unavailable, it automatically creates a realistic synthetic e-commerce dataset with more than 10,000 rows.

Dataset columns:

- `Order_ID`
- `Order_Date`
- `Product_Name`
- `Category`
- `Quantity`
- `Unit_Price`
- `Revenue`
- `Region`
- `Payment_Method`
- `Customer_Type`

Raw data is stored in `data/ecommerce_sales_raw.csv`.
Cleaned data is stored in `data/ecommerce_sales_cleaned.csv`.

## Technologies Used

- Python
- pandas
- NumPy
- Matplotlib
- Seaborn
- Streamlit
- Jupyter Notebook

## Analysis Performed

- Duplicate removal
- Missing-value handling
- Date conversion
- Data type correction
- Monthly sales trend analysis
- Revenue analysis by category and region
- Payment method distribution
- Top product analysis
- Customer type analysis
- Correlation heatmap

## Dashboard Pages

The dashboard is split into connected Streamlit pages:

- Home
- Sales Overview
- Product Performance
- Customers and Payments
- Data Explorer

## Dashboard Features

KPIs:

- Total Revenue
- Total Orders
- Average Order Value

Filters:

- Region
- Category
- Customer Type

Charts:

- Sales Trend
- Category Revenue
- Regional Revenue
- Payment Methods
- Top Products

All currency values are displayed as `Rs`.

## Key Insights

Generated insights are available in `report/business_insights.json` and the PDF summary report.

Current highlights:

- Best category: Home & Kitchen
- Worst category: Books
- Best region: North
- Worst region: Central
- Top revenue product: Robot Vacuum

## How to Run Locally

Open PowerShell in this project folder:

```powershell
cd "C:\Users\Priyanshu\OneDrive\Documents\New project\E-Commerce Sales Analytics Dashboard"
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Generate or refresh the data, visuals, notebook, and PDF report:

```powershell
python scripts\generate_project.py
```

Run the dashboard:

```powershell
python -m streamlit run dashboard\app.py
```

After Streamlit starts, copy the local URL shown in PowerShell and paste it into your browser. It is usually:

```text
http://localhost:8501
```

or:

```text
http://127.0.0.1:8501
```

## Project Structure

```text
E-Commerce Sales Analytics Dashboard/
├── dashboard/
│   ├── app.py
│   ├── home.py
│   ├── utils.py
│   └── pages/
│       ├── 1_Sales_Overview.py
│       ├── 2_Product_Performance.py
│       ├── 3_Customers_and_Payments.py
│       └── 4_Data_Explorer.py
├── data/
│   ├── dataset_source.txt
│   ├── ecommerce_sales_cleaned.csv
│   └── ecommerce_sales_raw.csv
├── notebooks/
│   └── analysis.ipynb
├── report/
│   ├── business_insights.json
│   └── ecommerce_sales_analytics_report.pdf
├── scripts/
│   └── generate_project.py
├── visuals/
│   ├── correlation_heatmap.png
│   ├── customer_type_analysis.png
│   ├── monthly_sales_trend.png
│   ├── payment_method_distribution.png
│   ├── revenue_by_category.png
│   ├── revenue_by_region.png
│   └── top_10_products_by_revenue.png
├── .gitignore
├── README.md
└── requirements.txt
```

## Suggested Git Commit Messages

- `Create ecommerce analytics dashboard project`
- `Add multipage Streamlit dashboard`
- `Convert dashboard currency formatting to Rs`
- `Add analysis report and business insights`

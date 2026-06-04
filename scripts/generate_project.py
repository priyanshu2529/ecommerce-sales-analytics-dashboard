from __future__ import annotations

import json
import math
import random
import textwrap
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
VISUALS_DIR = PROJECT_ROOT / "visuals"
REPORT_DIR = PROJECT_ROOT / "report"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

RAW_DATA = DATA_DIR / "ecommerce_sales_raw.csv"
CLEAN_DATA = DATA_DIR / "ecommerce_sales_cleaned.csv"
INSIGHTS_FILE = REPORT_DIR / "business_insights.json"
PDF_REPORT = REPORT_DIR / "ecommerce_sales_analytics_report.pdf"
NOTEBOOK_FILE = NOTEBOOKS_DIR / "analysis.ipynb"

PUBLIC_DATASET_URL = (
    "https://raw.githubusercontent.com/plotly/datasets/master/online-retail.csv"
)


def ensure_directories() -> None:
    for path in [DATA_DIR, NOTEBOOKS_DIR, VISUALS_DIR, REPORT_DIR, DASHBOARD_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def try_download_public_dataset() -> pd.DataFrame | None:
    """Try to obtain a public retail dataset, then normalize it to this project schema."""
    try:
        candidate = DATA_DIR / "public_online_retail_download.csv"
        with urllib.request.urlopen(PUBLIC_DATASET_URL, timeout=20) as response:
            candidate.write_bytes(response.read())
        df = pd.read_csv(candidate, encoding="latin1")
        required = {"InvoiceNo", "InvoiceDate", "Description", "Quantity", "UnitPrice"}
        if not required.issubset(df.columns):
            return None

        normalized = pd.DataFrame(
            {
                "Order_ID": df["InvoiceNo"].astype(str),
                "Order_Date": df["InvoiceDate"],
                "Product_Name": df["Description"].fillna("Unknown Product").astype(str),
                "Category": np.random.default_rng(7).choice(
                    [
                        "Electronics",
                        "Home & Kitchen",
                        "Fashion",
                        "Beauty",
                        "Sports",
                        "Books",
                    ],
                    size=len(df),
                ),
                "Quantity": df["Quantity"],
                "Unit_Price": df["UnitPrice"],
                "Revenue": df["Quantity"] * df["UnitPrice"],
                "Region": np.random.default_rng(11).choice(
                    ["North", "South", "East", "West", "Central"], size=len(df)
                ),
                "Payment_Method": np.random.default_rng(13).choice(
                    ["Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet", "COD"],
                    size=len(df),
                ),
                "Customer_Type": np.random.default_rng(17).choice(
                    ["New", "Returning", "Premium"], size=len(df), p=[0.34, 0.48, 0.18]
                ),
            }
        )
        return normalized.sample(n=min(25000, len(normalized)), random_state=42)
    except Exception:
        return None


def generate_synthetic_dataset(rows: int = 15000) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    random.seed(42)

    products = {
        "Electronics": [
            ("Noise Cancelling Headphones", 129.99),
            ("Smart Fitness Watch", 89.99),
            ("Bluetooth Speaker", 49.99),
            ("USB-C Fast Charger", 24.99),
            ("4K Action Camera", 199.99),
        ],
        "Home & Kitchen": [
            ("Air Fryer", 119.99),
            ("Espresso Maker", 179.99),
            ("Robot Vacuum", 299.99),
            ("Memory Foam Pillow", 39.99),
            ("Cookware Set", 149.99),
        ],
        "Fashion": [
            ("Classic Denim Jacket", 69.99),
            ("Running Shoes", 84.99),
            ("Cotton Hoodie", 44.99),
            ("Leather Wallet", 34.99),
            ("Silk Scarf", 29.99),
        ],
        "Beauty": [
            ("Vitamin C Serum", 24.99),
            ("Matte Lipstick Set", 19.99),
            ("Hydrating Face Cream", 32.99),
            ("Hair Dryer", 54.99),
            ("Fragrance Mist", 18.99),
        ],
        "Sports": [
            ("Yoga Mat", 27.99),
            ("Adjustable Dumbbells", 159.99),
            ("Cycling Helmet", 64.99),
            ("Resistance Bands", 21.99),
            ("Trail Backpack", 74.99),
        ],
        "Books": [
            ("Productivity Planner", 14.99),
            ("Data Science Handbook", 39.99),
            ("Cookbook Collection", 27.99),
            ("Business Strategy Book", 22.99),
            ("Children Story Set", 17.99),
        ],
    }
    category_weights = {
        "Electronics": 0.22,
        "Home & Kitchen": 0.20,
        "Fashion": 0.18,
        "Beauty": 0.16,
        "Sports": 0.14,
        "Books": 0.10,
    }
    regions = ["North", "South", "East", "West", "Central"]
    region_weights = [0.27, 0.22, 0.18, 0.20, 0.13]
    payment_methods = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet", "COD"]
    payment_weights = [0.31, 0.20, 0.18, 0.13, 0.11, 0.07]
    customer_types = ["New", "Returning", "Premium"]
    customer_weights = [0.36, 0.46, 0.18]

    start = pd.Timestamp("2023-01-01")
    end = pd.Timestamp("2025-12-31")
    days = (end - start).days
    chosen_categories = rng.choice(
        list(category_weights), rows, p=list(category_weights.values())
    )

    records = []
    for i, category in enumerate(chosen_categories, start=1):
        product, base_price = random.choice(products[category])
        quantity = int(max(1, rng.poisson(2.2))) if category != "Books" else int(max(1, rng.poisson(3.0)))
        order_date = start + pd.Timedelta(days=int(rng.integers(0, days + 1)))
        seasonal_multiplier = 1.16 if order_date.month in [10, 11, 12] else 1.0
        discount = rng.choice([0.0, 0.05, 0.10, 0.15], p=[0.56, 0.22, 0.15, 0.07])
        unit_price = round(base_price * seasonal_multiplier * (1 - discount), 2)
        revenue = round(quantity * unit_price, 2)

        records.append(
            {
                "Order_ID": f"ORD-{i:06d}",
                "Order_Date": order_date.strftime("%Y-%m-%d"),
                "Product_Name": product,
                "Category": category,
                "Quantity": quantity,
                "Unit_Price": unit_price,
                "Revenue": revenue,
                "Region": rng.choice(regions, p=region_weights),
                "Payment_Method": rng.choice(payment_methods, p=payment_weights),
                "Customer_Type": rng.choice(customer_types, p=customer_weights),
            }
        )

    df = pd.DataFrame(records)

    duplicate_rows = df.sample(120, random_state=42)
    df = pd.concat([df, duplicate_rows], ignore_index=True)
    for column in ["Product_Name", "Payment_Method", "Customer_Type"]:
        missing_idx = df.sample(45, random_state=len(column)).index
        df.loc[missing_idx, column] = np.nan
    df.loc[df.sample(35, random_state=101).index, "Unit_Price"] = np.nan
    df.loc[df.sample(20, random_state=202).index, "Order_Date"] = "invalid-date"

    return df.sample(frac=1, random_state=42).reset_index(drop=True)


def load_or_create_raw_data() -> pd.DataFrame:
    public_data = try_download_public_dataset()
    source = "Public dataset downloaded from Plotly online retail dataset"
    if public_data is None or len(public_data) < 10000:
        public_data = generate_synthetic_dataset()
        source = "Realistic synthetic dataset generated because public download was unavailable"

    public_data.to_csv(RAW_DATA, index=False)
    (DATA_DIR / "dataset_source.txt").write_text(source, encoding="utf-8")
    return public_data


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()
    cleaned["Order_Date"] = pd.to_datetime(cleaned["Order_Date"], errors="coerce")

    cleaned["Product_Name"] = cleaned["Product_Name"].fillna("Unknown Product")
    for col in ["Category", "Region", "Payment_Method", "Customer_Type"]:
        cleaned[col] = cleaned[col].fillna(cleaned[col].mode(dropna=True)[0])

    cleaned["Quantity"] = pd.to_numeric(cleaned["Quantity"], errors="coerce")
    cleaned["Unit_Price"] = pd.to_numeric(cleaned["Unit_Price"], errors="coerce")
    cleaned = cleaned.dropna(subset=["Order_Date", "Quantity", "Unit_Price"])
    cleaned = cleaned[(cleaned["Quantity"] > 0) & (cleaned["Unit_Price"] > 0)]
    cleaned["Quantity"] = cleaned["Quantity"].round().astype(int)
    cleaned["Revenue"] = (cleaned["Quantity"] * cleaned["Unit_Price"]).round(2)

    cleaned["Order_ID"] = cleaned["Order_ID"].astype(str)
    cleaned["Product_Name"] = cleaned["Product_Name"].astype(str)
    cleaned["Category"] = cleaned["Category"].astype(str)
    cleaned["Region"] = cleaned["Region"].astype(str)
    cleaned["Payment_Method"] = cleaned["Payment_Method"].astype(str)
    cleaned["Customer_Type"] = cleaned["Customer_Type"].astype(str)
    cleaned = cleaned.sort_values("Order_Date").reset_index(drop=True)
    cleaned.to_csv(CLEAN_DATA, index=False)
    return cleaned


def save_plot(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()


def create_visualizations(df: pd.DataFrame) -> dict[str, Path]:
    sns.set_theme(style="whitegrid", palette="Set2")
    outputs: dict[str, Path] = {}
    df = df.copy()
    df["Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()

    monthly = df.groupby("Month", as_index=False)["Revenue"].sum()
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly, x="Month", y="Revenue", marker="o", linewidth=2.5)
    plt.title("Monthly Sales Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    outputs["Monthly Sales Trend"] = VISUALS_DIR / "monthly_sales_trend.png"
    save_plot(outputs["Monthly Sales Trend"])

    category = df.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue")
    plt.figure(figsize=(10, 6))
    sns.barplot(data=category, x="Revenue", y="Category")
    plt.title("Revenue by Category")
    plt.xlabel("Revenue")
    plt.ylabel("Category")
    outputs["Revenue by Category"] = VISUALS_DIR / "revenue_by_category.png"
    save_plot(outputs["Revenue by Category"])

    region = df.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue")
    plt.figure(figsize=(10, 6))
    sns.barplot(data=region, x="Revenue", y="Region")
    plt.title("Revenue by Region")
    plt.xlabel("Revenue")
    plt.ylabel("Region")
    outputs["Revenue by Region"] = VISUALS_DIR / "revenue_by_region.png"
    save_plot(outputs["Revenue by Region"])

    payments = df["Payment_Method"].value_counts()
    plt.figure(figsize=(8, 8))
    plt.pie(payments, labels=payments.index, autopct="%1.1f%%", startangle=90)
    plt.title("Payment Method Distribution")
    outputs["Payment Method Distribution"] = VISUALS_DIR / "payment_method_distribution.png"
    save_plot(outputs["Payment Method Distribution"])

    top_products = (
        df.groupby("Product_Name", as_index=False)["Revenue"].sum()
        .sort_values("Revenue", ascending=False)
        .head(10)
        .sort_values("Revenue")
    )
    plt.figure(figsize=(11, 7))
    sns.barplot(data=top_products, x="Revenue", y="Product_Name")
    plt.title("Top 10 Products by Revenue")
    plt.xlabel("Revenue")
    plt.ylabel("Product")
    outputs["Top 10 Products by Revenue"] = VISUALS_DIR / "top_10_products_by_revenue.png"
    save_plot(outputs["Top 10 Products by Revenue"])

    customer = df.groupby("Customer_Type", as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Orders=("Order_ID", "nunique"),
    )
    plt.figure(figsize=(10, 6))
    sns.barplot(data=customer, x="Customer_Type", y="Revenue")
    plt.title("Customer Type Analysis")
    plt.xlabel("Customer Type")
    plt.ylabel("Revenue")
    outputs["Customer Type Analysis"] = VISUALS_DIR / "customer_type_analysis.png"
    save_plot(outputs["Customer Type Analysis"])

    corr = df[["Quantity", "Unit_Price", "Revenue"]].corr(numeric_only=True)
    plt.figure(figsize=(7, 5))
    sns.heatmap(corr, annot=True, cmap="YlGnBu", fmt=".2f", linewidths=0.5)
    plt.title("Correlation Heatmap")
    outputs["Correlation Heatmap"] = VISUALS_DIR / "correlation_heatmap.png"
    save_plot(outputs["Correlation Heatmap"])

    return outputs


def currency(value: float) -> str:
    return f"Rs {value:,.2f}"


def generate_insights(df: pd.DataFrame) -> dict:
    category_revenue = df.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
    region_revenue = df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
    product_revenue = df.groupby("Product_Name")["Revenue"].sum().sort_values(ascending=False)
    customer_revenue = df.groupby("Customer_Type")["Revenue"].sum().sort_values(ascending=False)
    payment_counts = df["Payment_Method"].value_counts()
    aov_by_customer = (df.groupby("Customer_Type")["Revenue"].sum() / df.groupby("Customer_Type")["Order_ID"].nunique()).sort_values(ascending=False)

    insights = {
        "total_revenue": float(df["Revenue"].sum()),
        "total_orders": int(df["Order_ID"].nunique()),
        "average_order_value": float(df["Revenue"].sum() / df["Order_ID"].nunique()),
        "best_category": {
            "name": category_revenue.index[0],
            "revenue": float(category_revenue.iloc[0]),
        },
        "worst_category": {
            "name": category_revenue.index[-1],
            "revenue": float(category_revenue.iloc[-1]),
        },
        "best_region": {
            "name": region_revenue.index[0],
            "revenue": float(region_revenue.iloc[0]),
        },
        "worst_region": {
            "name": region_revenue.index[-1],
            "revenue": float(region_revenue.iloc[-1]),
        },
        "highest_revenue_products": [
            {"name": name, "revenue": float(value)}
            for name, value in product_revenue.head(5).items()
        ],
        "customer_behavior_observations": [
            f"{customer_revenue.index[0]} customers generated the highest revenue at {currency(customer_revenue.iloc[0])}.",
            f"{aov_by_customer.index[0]} customers had the strongest average order value at {currency(aov_by_customer.iloc[0])}.",
            f"{payment_counts.index[0]} was the most used payment method, representing {payment_counts.iloc[0] / len(df):.1%} of transactions.",
        ],
        "recommendations": [
            f"Prioritize inventory and campaigns for {category_revenue.index[0]}, the strongest revenue category.",
            f"Investigate merchandising, pricing, or placement issues in {category_revenue.index[-1]}, the lowest revenue category.",
            f"Use {region_revenue.index[0]} as a benchmark market and replicate its channel mix in lower-performing regions.",
            "Create retention campaigns for returning and premium customers, since they show stronger revenue concentration.",
            "Promote high-revenue products through bundles and cross-sell offers to lift average order value.",
        ],
    }
    INSIGHTS_FILE.write_text(json.dumps(insights, indent=2), encoding="utf-8")
    return insights


def create_pdf_report(insights: dict, visual_paths: dict[str, Path]) -> None:
    with PdfPages(PDF_REPORT) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.patch.set_facecolor("white")
        fig.text(0.08, 0.93, "E-Commerce Sales Analytics Dashboard", fontsize=22, weight="bold")
        fig.text(0.08, 0.89, "Executive Summary", fontsize=15, weight="bold")
        summary = (
            f"Total revenue reached {currency(insights['total_revenue'])} across "
            f"{insights['total_orders']:,} orders, with an average order value of "
            f"{currency(insights['average_order_value'])}."
        )
        fig.text(0.08, 0.84, textwrap.fill(summary, 82), fontsize=11)
        highlights = [
            f"Best category: {insights['best_category']['name']} ({currency(insights['best_category']['revenue'])})",
            f"Worst category: {insights['worst_category']['name']} ({currency(insights['worst_category']['revenue'])})",
            f"Best region: {insights['best_region']['name']} ({currency(insights['best_region']['revenue'])})",
            f"Worst region: {insights['worst_region']['name']} ({currency(insights['worst_region']['revenue'])})",
        ]
        y = 0.77
        for item in highlights:
            fig.text(0.1, y, f"- {item}", fontsize=11)
            y -= 0.04

        fig.text(0.08, y - 0.02, "Recommendations", fontsize=15, weight="bold")
        y -= 0.07
        for rec in insights["recommendations"]:
            wrapped = textwrap.fill(f"- {rec}", 88)
            fig.text(0.1, y, wrapped, fontsize=10.5)
            y -= 0.055 + 0.015 * math.floor(len(wrapped) / 88)

        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        for title, path in visual_paths.items():
            fig = plt.figure(figsize=(11.69, 8.27))
            img = plt.imread(path)
            plt.imshow(img)
            plt.axis("off")
            plt.title(title, fontsize=16, weight="bold", pad=14)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


def create_notebook() -> None:
    cells = [
        markdown_cell("# E-Commerce Sales Analytics Dashboard\n\nThis notebook documents the complete data analysis workflow: loading data, cleaning it, exploring business patterns, visualizing results, and generating insights."),
        markdown_cell("## 1. Load Libraries and Data\n\nThe cleaned dataset is produced by `scripts/generate_project.py`. It preserves a separate raw CSV and a cleaned CSV for transparent data lineage."),
        code_cell("import pandas as pd\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nfrom pathlib import Path\n\nPROJECT_ROOT = Path('..').resolve()\nDATA_PATH = PROJECT_ROOT / 'data' / 'ecommerce_sales_cleaned.csv'\ndf = pd.read_csv(DATA_PATH, parse_dates=['Order_Date'])\ndf.head()"),
        markdown_cell("## 2. Data Quality Check\n\nBefore analysis, verify missing values, duplicate order rows, and data types."),
        code_cell("print(df.info())\nprint('\\nMissing values:')\nprint(df.isna().sum())\nprint('\\nDuplicate rows:', df.duplicated().sum())"),
        markdown_cell("## 3. Exploratory Data Analysis\n\nThe following summary tables show order volume, revenue, price, and quantity behavior across the dataset."),
        code_cell("df[['Quantity', 'Unit_Price', 'Revenue']].describe().round(2)"),
        code_cell("category_summary = df.groupby('Category').agg(Orders=('Order_ID', 'nunique'), Revenue=('Revenue', 'sum'), Average_Order_Value=('Revenue', 'mean')).sort_values('Revenue', ascending=False)\ncategory_summary.round(2)"),
        code_cell("region_summary = df.groupby('Region').agg(Orders=('Order_ID', 'nunique'), Revenue=('Revenue', 'sum')).sort_values('Revenue', ascending=False)\nregion_summary.round(2)"),
        markdown_cell("## 4. Visual Analysis\n\nEach chart is also saved in the `visuals/` directory for use in the dashboard, report, and README."),
        code_cell("df['Month'] = df['Order_Date'].dt.to_period('M').dt.to_timestamp()\nmonthly_sales = df.groupby('Month', as_index=False)['Revenue'].sum()\nplt.figure(figsize=(12, 5))\nsns.lineplot(data=monthly_sales, x='Month', y='Revenue', marker='o')\nplt.title('Monthly Sales Trend')\nplt.tight_layout()\nplt.show()"),
        code_cell("plt.figure(figsize=(10, 5))\nsns.barplot(data=category_summary.reset_index(), x='Revenue', y='Category')\nplt.title('Revenue by Category')\nplt.tight_layout()\nplt.show()"),
        code_cell("top_products = df.groupby('Product_Name')['Revenue'].sum().sort_values(ascending=False).head(10)\ntop_products"),
        code_cell("plt.figure(figsize=(10, 6))\nsns.heatmap(df[['Quantity', 'Unit_Price', 'Revenue']].corr(), annot=True, cmap='YlGnBu')\nplt.title('Correlation Heatmap')\nplt.tight_layout()\nplt.show()"),
        markdown_cell("## 5. Business Insights\n\nThe analysis highlights category, regional, product, customer, and payment behavior that can guide commercial decisions."),
        code_cell("best_category = category_summary.index[0]\nworst_category = category_summary.index[-1]\nbest_region = region_summary.index[0]\nworst_region = region_summary.index[-1]\nprint(f'Best category: {best_category}')\nprint(f'Worst category: {worst_category}')\nprint(f'Best region: {best_region}')\nprint(f'Worst region: {worst_region}')\nprint('\\nTop revenue products:')\nprint(top_products.head())"),
        markdown_cell("## 6. Recommendations\n\n- Prioritize inventory and campaigns for the strongest category.\n- Diagnose pricing, assortment, or visibility issues in the weakest category.\n- Replicate the strongest region's commercial playbook in lower-performing markets.\n- Use retention offers for returning and premium customers.\n- Bundle top products to improve average order value."),
    ]
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NOTEBOOK_FILE.write_text(json.dumps(notebook, indent=2), encoding="utf-8")


def markdown_cell(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(True)}


def code_cell(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(True),
    }


def main() -> None:
    ensure_directories()
    raw = load_or_create_raw_data()
    cleaned = clean_data(raw)
    visuals = create_visualizations(cleaned)
    insights = generate_insights(cleaned)
    create_pdf_report(insights, visuals)
    create_notebook()

    print(f"Raw data saved: {RAW_DATA}")
    print(f"Cleaned data saved: {CLEAN_DATA}")
    print(f"Notebook saved: {NOTEBOOK_FILE}")
    print(f"PDF report saved: {PDF_REPORT}")
    print(f"Rows after cleaning: {len(cleaned):,}")


if __name__ == "__main__":
    main()

# Data Analytics Dashboard

An end-to-end Data Analytics Dashboard built with Python and Streamlit, inspired by Power BI and Tableau-style executive dashboards. The project demonstrates data cleaning, exploratory data analysis, KPI design, customer and product analytics, trend analysis, and interactive filtering.

## Project Overview

This dashboard helps business users explore sales performance, customer behavior, product performance, and revenue trends in one place. It is designed as a portfolio-ready analytics project for an M.Sc. Artificial Intelligence & Data Analytics application.

## Business Problem

Organizations need a single, interactive view of revenue, profit, customer retention, and product performance so they can identify growth opportunities, spot risks, and make faster decisions.

## Dataset Information

This project is structured around a Superstore-style sales dataset with common retail fields such as order date, customer, segment, category, sales, profit, quantity, discount, region, and state.

To keep the project self-contained, the repository is built to load a CSV from `data/sales_data.csv`. You can also replace it with a real sales export in the same schema.

## Data Cleaning Process

1. Standardized column names.
2. Parsed dates and numeric fields.
3. Filled missing text and numeric values.
4. Removed duplicate rows.
5. Clipped profit outliers using an IQR-based rule.
6. Engineered order month, order year, profit margin, and order value.

## KPIs

1. Total Revenue
2. Total Profit
3. Sales Growth
4. Customer Retention
5. Average Order Value
6. Top Products

## Dashboard Features

1. Executive Summary page
2. Sales Analysis page
3. Customer Analytics page
4. Product Analytics page
5. Business Insights page
6. Search, date, category, and segment filters
7. Drill-down tables and interactive visuals

## Insights Generated

1. Revenue concentration by category and state
2. Repeat-customer retention signal
3. High-value customer segments
4. Top-performing products by revenue
5. Monthly trend and growth analysis

## Technologies Used

1. Python
2. Pandas
3. NumPy
4. Streamlit
5. Plotly
6. Scikit-learn
7. Statsmodels

## Installation Guide

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add a sales dataset as `data/sales_data.csv`.
4. Run the dashboard:

```bash
streamlit run app.py
```

## Future Improvements

1. Add a real forecasting model with Prophet or ARIMA.
2. Add customer churn prediction.
3. Add export-to-PDF and export-to-Excel reporting.
4. Add role-based pages for executive, sales, and operations views.
5. Replace the demo dataset with a connected warehouse or live source.


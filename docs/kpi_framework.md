# Retail KPI framework

```mermaid
flowchart TD
 R[Retailer revenue] --> H[Active households]
 R --> F[Trips per active household]
 R --> A[Revenue per trip]
 F --> B[Distinct baskets]
 A --> B
 A --> M[Category and deal mix]
 H --> C[First observed and returning households]
```

Revenue equals H × F × A. The first three branches multiply. Lower branches are inputs or diagnostics. Baskets appear twice and cancel. Use unrounded factors. For comparable monthly and weekly periods the [independent check](../notebooks/05_sales_performance_and_revenue_drivers.ipynb) requires residuals below half a cent. A month needs every calendar date and a retail week needs seven dates. Suppress comparisons across gaps. Complete observed dates still cannot guarantee all stores reported.

Revenue per household equals F × A. For planning, distinguish larger audiences from higher spend among existing visitors. Repeat purchase and observed first visits describe activity within this panel. They cannot identify acquisition or lifetime value.

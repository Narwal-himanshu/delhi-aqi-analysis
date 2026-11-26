# Delhi Air Quality Analysis using R

A Project-Based Learning (PBL) analysis of daily Air Quality Index (AQI) records for Delhi from **January 2015 to July 2020**. The project uses R for data import, cleaning, descriptive statistics, sorting, matrices, visualization, correlation analysis, and repeatable reporting.

> The generated `Delhi_AQI_Analysis_Report.docx` is intentionally excluded from this repository.

## Contents

- [Objectives](#objectives)
- [Dataset](#dataset)
- [Project structure](#project-structure)
- [Workflow and steps](#workflow-and-steps)
- [Diagrams](#diagrams)
- [Key findings](#key-findings)
- [Visual outputs](#visual-outputs)
- [How to run](#how-to-run)
- [Interactive dashboard](#interactive-dashboard)
- [Limitations and future work](#limitations-and-future-work)

## Objectives

1. Import and clean the Delhi AQI dataset using R.
2. Calculate mean, median, mode, maximum, and minimum AQI.
3. Sort to find the most polluted days and use a matrix to find the worst and best months.
4. Visualize AQI with bar, pie, line, box, and scatter plots.
5. Measure pollutant correlation with AQI.
6. Print a yearly report using functions and loops.

## Dataset

| Item | Detail |
| --- | --- |
| Source | CPCB air quality data, distributed as Kaggle `Air Quality Data in India (2015-2020)` |
| Raw file | `city_day.csv` |
| Raw size | 29,531 rows, 16 columns |
| City analyzed | Delhi |
| Period | 2015-01-01 to 2020-07-31 |
| Valid AQI records | 1,999 days |
| Cleaned output | `delhi_aqi_cleaned.csv` / `delhi_aqi_cleaned_2.csv` |

AQI categories used in the analysis:

| AQI range | Category |
| --- | --- |
| 0-50 | Good |
| 51-100 | Satisfactory |
| 101-200 | Moderate |
| 201-300 | Poor |
| 301-400 | Very Poor |
| 401-500 | Severe |

## Project structure

| File | Purpose |
| --- | --- |
| `delhi_aqi_analysis.R` | Complete analysis script (steps 1-10) |
| `city_day.csv` | Raw input data |
| `delhi_aqi_cleaned.csv`, `delhi_aqi_cleaned_2.csv` | Cleaned Delhi-only data |
| `R Console.txt`, `R2 Console.txt` | Saved R execution output |
| `PBL report Template.docx` | Report template |
| `docs/images/` | Diagrams and charts exported from the project presentation |
| `.gitignore` | Keeps the generated report out of the repository |

## Workflow and steps

| Step | What happens | R feature used |
| --- | --- | --- |
| 1. Import | Load the CSV and keep Delhi rows | `read.csv()` |
| 2. Clean | Parse dates, drop missing AQI, derive `Year`, `Month`, `Season` | `as.Date()`, `format()`, `is.na()`, `sapply()` |
| 3. Describe | Mean, median, mode, max, min | `mean()`, `median()`, custom `get_mode()` |
| 4. Sort | Top 10 most polluted days | `order(-AQI)` |
| 5. Matrix | Year x Month average AQI, worst/best month | `tapply()`, `which(..., arr.ind = TRUE)` |
| 6. Visualize | Bar, pie, line, box, scatter plots | `ggplot2`, `pie()` |
| 7. Correlate | Pollutant correlation with AQI | `cor(..., use = "complete.obs")` |
| 8. Report | AQI label and yearly summary | `if/else`, user functions, `for` loop |
| 9. Export | Save cleaned data | `write.csv()` |

The implementation flow used in the presentation:

```text
CSV file -> read.csv() -> Delhi filter + cleaning -> statistics / sorting / matrix
         -> ggplot2 charts + correlation -> yearly report -> cleaned CSV
```

## Diagrams

| Implementation workflow | Entity / schema design |
| --- | --- |
| ![Implementation workflow](docs/images/workflow-implementation.jpg) | ![Entity and schema design](docs/images/er-schema.jpg) |

| R feature mapping | Results summary |
| --- | --- |
| ![R feature mapping](docs/images/r-features-table.jpg) | ![Results and discussion](docs/images/results-discussion.jpg) |

The schema is a single logical entity, **Delhi AQI Record**, with date, pollutant columns, AQI/bucket, and derived `Year`, `Month`, and `Season` fields. Results (statistics, matrix, top days, correlations, plots) are generated from it. There is no database; the diagram describes the structure of the data frames produced by the R script.

## Key findings

- Overall average AQI: **259.49** (Poor); median **257**; mode **123**.
- Peak AQI: **716** on **2016-11-07**; minimum: **29** on **2017-07-31**.
- Worst month: **November 2016**, average **474.8**. Best month: **July 2017**, average **67.2**.
- Worst seasons: **Post-Monsoon (356.4)** and **Winter (343.2)**; cleanest: **Monsoon (143.1)**.
- Strongest AQI correlations: **PM10 (0.89)**, **PM2.5 (0.88)**, **NO2 (0.71)**.
- Average AQI fell from **301.4 (2016)** to **232.1 (2019)** and **181.7 (2020, Jan-Jul only)**.
- Severe days (>400 AQI) dropped from **85 in 2016** to **3 in 2020 (partial year)**.
- April 2020 averaged **113.0** versus **219.4** in April 2019, reflecting the lockdown period.

Yearly average AQI:

| Year | Average AQI | Category |
| --- | --- | --- |
| 2015 | 297.0 | Poor |
| 2016 | 301.4 | Very Poor |
| 2017 | 256.7 | Poor |
| 2018 | 249.2 | Poor |
| 2019 | 232.1 | Poor |
| 2020 | 181.7 | Moderate (Jan-Jul) |

Pollutant correlation with AQI:

| Pollutant | Correlation |
| --- | --- |
| PM10 | 0.89 |
| PM2.5 | 0.88 |
| NO2 | 0.71 |
| SO2 | 0.41 |
| O3 | 0.32 |
| CO | 0.25 |

## Visual outputs

| AQI category distribution | Monthly AQI trend |
| --- | --- |
| ![AQI category pie chart](docs/images/chart-pie.jpg) | ![Monthly AQI line chart](docs/images/chart-line.jpg) |

| AQI by season | PM2.5 vs AQI |
| --- | --- |
| ![Seasonal boxplot](docs/images/chart-box.jpg) | ![PM2.5 scatter plot](docs/images/chart-scatter.jpg) |

Presentation chart slides:

![Yearly, pie, and line charts](docs/images/charts-yearly-pie-line.jpg)

![Boxplot and scatter charts](docs/images/charts-box-scatter.jpg)

Saved console output:

![R console summary](docs/images/console-output.jpg)

## How to run

1. Install R 4.x and place all files in the same working directory.
2. Install the required packages:

   ```r
   install.packages(c("dplyr", "ggplot2"))
   ```

3. Run the analysis from the repository root:

   ```bash
   Rscript delhi_aqi_analysis.R
   ```

   Or open `delhi_aqi_analysis.R` in RStudio and source it.

The script prints summary statistics, monthly matrices, correlations, and yearly reports, opens the graphics windows for the charts, and writes the cleaned data to `delhi_aqi_cleaned.csv`.

## Interactive dashboard

A Streamlit dashboard is available in `streamlit_app.py`. Start it from the repository root:

```bash
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

Then open `http://localhost:8501`. To show it to someone on the same Wi-Fi, use the Network URL printed in the terminal.

## Limitations and future work

- 2020 data covers only January to July, so full-year comparisons are not possible.
- The analysis is city-wide and does not compare individual monitoring stations.
- Add recent CPCB data beyond 2020.
- Compare Delhi with other Indian cities.
- Build an interactive Shiny dashboard for station-wise exploration.

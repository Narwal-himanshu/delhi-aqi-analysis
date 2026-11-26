# ============================================================
# PBL: Delhi Air Quality (AQI) Analysis using R
# Dataset: Kaggle "Air Quality Data in India (2015-2020)" -> city_day.csv
# ============================================================

# install.packages(c("dplyr", "ggplot2"))
library(dplyr)
library(ggplot2)

# ---- 1. Import data ----
aqi_all <- read.csv("city_day.csv", stringsAsFactors = FALSE)
str(aqi_all)
head(aqi_all)

# ---- 2. Filter Delhi and clean ----
delhi <- aqi_all[aqi_all$City == "Delhi", ]
cat("Missing values per column:\n")
print(colSums(is.na(delhi)))

delhi$Date  <- as.Date(delhi$Date)
delhi       <- delhi[!is.na(delhi$AQI), ]          # remove rows without AQI
delhi$Year  <- as.numeric(format(delhi$Date, "%Y"))
delhi$Month <- as.numeric(format(delhi$Date, "%m"))

# Function with if/else to assign a season
get_season <- function(m) {
  if (m %in% c(12, 1, 2)) {
    "Winter"
  } else if (m %in% 3:6) {
    "Summer"
  } else if (m %in% 7:9) {
    "Monsoon"
  } else {
    "Post-Monsoon"
  }
}
delhi$Season <- sapply(delhi$Month, get_season)

# ---- 3. Descriptive statistics (mean, median, mode) ----
get_mode <- function(v) {
  u <- unique(v)
  u[which.max(tabulate(match(v, u)))]
}
cat("\nMean AQI   :", round(mean(delhi$AQI), 2))
cat("\nMedian AQI :", median(delhi$AQI))
cat("\nMode AQI   :", get_mode(round(delhi$AQI)))
cat("\nMax AQI    :", max(delhi$AQI), "on", as.character(delhi$Date[which.max(delhi$AQI)]))
cat("\nMin AQI    :", min(delhi$AQI), "on", as.character(delhi$Date[which.min(delhi$AQI)]), "\n")

# Yearly and seasonal averages
yearly_avg <- aggregate(AQI ~ Year, data = delhi, FUN = mean)
season_avg <- aggregate(AQI ~ Season, data = delhi, FUN = mean)
print(yearly_avg)
print(season_avg)

# ---- 4. Sorting: top 10 most polluted days ----
top10 <- delhi[order(-delhi$AQI), c("Date", "AQI", "PM2.5", "PM10", "AQI_Bucket")][1:10, ]
cat("\nTop 10 most polluted days:\n")
print(top10)

# ---- 5. Matrix: Year x Month average AQI, find max & min position ----
aqi_matrix <- tapply(delhi$AQI, list(delhi$Year, delhi$Month), mean)
print(round(aqi_matrix, 1))

max_pos <- which(aqi_matrix == max(aqi_matrix, na.rm = TRUE), arr.ind = TRUE)
min_pos <- which(aqi_matrix == min(aqi_matrix, na.rm = TRUE), arr.ind = TRUE)
cat("\nWorst month: ", month.name[as.numeric(colnames(aqi_matrix)[max_pos[1, 2]])],
    rownames(aqi_matrix)[max_pos[1, 1]], "- Avg AQI", round(max(aqi_matrix, na.rm = TRUE), 1))
cat("\nBest month : ", month.name[as.numeric(colnames(aqi_matrix)[min_pos[1, 2]])],
    rownames(aqi_matrix)[min_pos[1, 1]], "- Avg AQI", round(min(aqi_matrix, na.rm = TRUE), 1), "\n")

# ---- 6. Visualizations ----

# 6a. Bar chart: yearly average AQI
ggplot(yearly_avg, aes(x = factor(Year), y = AQI)) +
  geom_col(fill = "tomato") +
  labs(title = "Delhi Average AQI by Year", x = "Year", y = "Average AQI")

# 6b. Pie chart: AQI category distribution
bucket_count <- table(delhi$AQI_Bucket)
pie(bucket_count, labels = paste0(names(bucket_count), " (", bucket_count, ")"),
    col = rainbow(length(bucket_count)), main = "Delhi AQI Category Distribution")

# 6c. Line chart: monthly average AQI trend
monthly <- aggregate(AQI ~ Year + Month, data = delhi, FUN = mean)
monthly$Date <- as.Date(paste(monthly$Year, monthly$Month, "01", sep = "-"))
ggplot(monthly, aes(x = Date, y = AQI)) +
  geom_line(color = "darkblue") +
  geom_point() +
  labs(title = "Monthly Average AQI Trend in Delhi", x = "Date", y = "AQI")

# 6d. Boxplot: AQI by season
ggplot(delhi, aes(x = Season, y = AQI, fill = Season)) +
  geom_boxplot(show.legend = FALSE) +
  labs(title = "AQI Distribution by Season", x = "Season", y = "AQI")

# 6e. Scatterplot: PM2.5 vs AQI
ggplot(delhi, aes(x = PM2.5, y = AQI)) +
  geom_point(alpha = 0.4, color = "purple") +
  labs(title = "PM2.5 vs AQI", x = "PM2.5", y = "AQI")

# ---- 7. Correlation of pollutants with AQI ----
pollutants <- c("PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "AQI")
cor_matrix <- cor(delhi[, pollutants], use = "complete.obs")
print(round(cor_matrix, 2))
cat("\nCorrelation of each pollutant with AQI:\n")
print(sort(round(cor_matrix[, "AQI"], 2), decreasing = TRUE))

# ---- 8. Functions + loops: yearly report ----
aqi_category <- function(x) {
  if (x <= 50) "Good"
  else if (x <= 100) "Satisfactory"
  else if (x <= 200) "Moderate"
  else if (x <= 300) "Poor"
  else if (x <= 400) "Very Poor"
  else "Severe"
}

year_report <- function(y) {
  d <- delhi[delhi$Year == y, ]
  cat("\n--- Report for", y, "---")
  cat("\nDays recorded :", nrow(d))
  cat("\nAverage AQI   :", round(mean(d$AQI), 1), "(", aqi_category(mean(d$AQI)), ")")
  cat("\nWorst day     :", as.character(d$Date[which.max(d$AQI)]), "AQI", max(d$AQI))
  cat("\nSevere days   :", sum(d$AQI > 400), "\n")
}

for (y in sort(unique(delhi$Year))) {
  year_report(y)
}

# ---- 9. Export cleaned data ----
write.csv(delhi, "delhi_aqi_cleaned.csv", row.names = FALSE)

# ---- 10. Conclusion (write in your report) ----
# - Which year/season had the worst air quality?
# - Which pollutant correlates most with AQI?
# - Did AQI improve in 2020 (lockdown)?

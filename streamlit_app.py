from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Delhi AQI Dashboard", layout="wide")

SEASON_ORDER = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
CATEGORY_ORDER = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
CATEGORY_COLORS = {
    "Good": "#2ecc71",
    "Satisfactory": "#f1c40f",
    "Moderate": "#f39c12",
    "Poor": "#e67e22",
    "Very Poor": "#d35400",
    "Severe": "#c0392b",
}
POLLUTANTS = [
    "PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO",
    "SO2", "O3", "Benzene", "Toluene", "Xylene",
]


@st.cache_data
def load_data():
    path = Path(__file__).with_name("delhi_aqi_cleaned.csv")
    data = pd.read_csv(path, parse_dates=["Date"])
    data["Season"] = pd.Categorical(data["Season"], categories=SEASON_ORDER, ordered=True)
    data["AQI_Bucket"] = pd.Categorical(
        data["AQI_Bucket"], categories=CATEGORY_ORDER, ordered=True
    )
    return data


def show_empty_state():
    st.warning("No records match the current filters. Adjust the sidebar selections.")
    st.stop()


data = load_data()

st.title("Delhi Air Quality Dashboard")
st.caption(
    "Daily AQI records for Delhi, January 2015 to July 2020. "
    "Built from the R analysis project."
)

st.sidebar.header("Filters")
years = st.sidebar.slider(
    "Year range",
    min_value=int(data["Year"].min()),
    max_value=int(data["Year"].max()),
    value=(int(data["Year"].min()), int(data["Year"].max())),
)
seasons = st.sidebar.multiselect(
    "Season",
    options=SEASON_ORDER,
    default=SEASON_ORDER,
)
categories = st.sidebar.multiselect(
    "AQI category",
    options=CATEGORY_ORDER,
    default=CATEGORY_ORDER,
)
st.sidebar.markdown("---")
st.sidebar.caption("Note: 2020 contains data only through July.")

filtered = data[
    data["Year"].between(years[0], years[1])
    & data["Season"].isin(seasons)
    & data["AQI_Bucket"].isin(categories)
].copy()

if filtered.empty:
    show_empty_state()

worst = filtered.loc[filtered["AQI"].idxmax()]
best = filtered.loc[filtered["AQI"].idxmin()]
avg_aqi = filtered["AQI"].mean()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Days analyzed", f"{len(filtered):,}")
kpi2.metric("Average AQI", f"{avg_aqi:.1f}")
kpi3.metric("Worst day", f"{worst['AQI']:.0f}", str(worst["Date"].date()))
kpi4.metric("Best day", f"{best['AQI']:.0f}", str(best["Date"].date()))

tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "Trends", "Seasons & Pollutants", "Data"]
)

with tab1:
    left, right = st.columns([2, 1])

    with left:
        st.subheader("Average AQI by year")
        yearly = filtered.groupby("Year", as_index=False)["AQI"].mean()
        fig = px.bar(
            yearly,
            x="Year",
            y="AQI",
            text=yearly["AQI"].round(1),
            color="AQI",
            color_continuous_scale="YlOrRd",
            labels={"AQI": "Average AQI"},
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False, yaxis_range=[0, yearly["AQI"].max() * 1.18])
        st.plotly_chart(fig)

    with right:
        st.subheader("Category distribution")
        counts = filtered["AQI_Bucket"].value_counts().reindex(CATEGORY_ORDER).dropna()
        counts = counts[counts > 0]
        fig = px.pie(
            names=counts.index.astype(str),
            values=counts.values,
            color=counts.index.astype(str),
            color_discrete_map=CATEGORY_COLORS,
            hole=0.45,
        )
        st.plotly_chart(fig)

    st.subheader("Top 10 most polluted days")
    top = filtered.nlargest(10, "AQI")[
        ["Date", "AQI", "PM2.5", "PM10", "AQI_Bucket"]
    ].copy()
    top["Date"] = top["Date"].dt.date
    top["PM2.5"] = top["PM2.5"].round(2)
    top["PM10"] = top["PM10"].round(2)
    st.dataframe(top, hide_index=True, width="stretch")

with tab2:
    st.subheader("Monthly average AQI trend")
    monthly = (
        filtered.groupby(pd.Grouper(key="Date", freq="MS"))["AQI"]
        .mean()
        .reset_index()
        .dropna()
    )
    fig = px.line(monthly, x="Date", y="AQI", markers=True)
    fig.update_layout(hovermode="x unified", yaxis_range=[0, monthly["AQI"].max() * 1.1])
    st.plotly_chart(fig)

    st.subheader("Year x Month AQI matrix")
    matrix = filtered.pivot_table(
        index="Year", columns="Month", values="AQI", aggfunc="mean"
    )
    month_labels = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
    }
    matrix = matrix.rename(columns=month_labels)
    fig = px.imshow(
        matrix,
        aspect="auto",
        color_continuous_scale="YlOrRd",
        labels={"x": "Month", "y": "Year", "color": "Avg AQI"},
        text_auto=".0f",
    )
    st.plotly_chart(fig)

with tab3:
    left, right = st.columns([1, 1])

    with left:
        st.subheader("AQI distribution by season")
        fig = px.box(
            filtered,
            x="Season",
            y="AQI",
            color="Season",
            category_orders={"Season": SEASON_ORDER},
            points=False,
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig)

    with right:
        st.subheader("Pollutant correlation with AQI")
        corr = filtered[POLLUTANTS + ["AQI"]].corr(numeric_only=True)["AQI"]
        corr = corr.drop("AQI").sort_values()
        fig = px.bar(
            x=corr.values,
            y=corr.index,
            orientation="h",
            text=corr.round(2),
            color=corr.values,
            color_continuous_scale="Blues",
            labels={"x": "Correlation", "y": "Pollutant"},
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig)

    st.subheader("Pollutant vs AQI")
    pollutant = st.selectbox("Pollutant", options=POLLUTANTS, index=0)
    fig = px.scatter(
        filtered,
        x=pollutant,
        y="AQI",
        color="Season",
        category_orders={"Season": SEASON_ORDER},
        opacity=0.55,
        labels={pollutant: pollutant, "AQI": "AQI"},
    )
    st.plotly_chart(fig)

with tab4:
    st.subheader("Filtered records")
    st.dataframe(filtered, hide_index=True, width="stretch")
    st.download_button(
        "Download filtered CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="delhi_aqi_filtered.csv",
        mime="text/csv",
    )

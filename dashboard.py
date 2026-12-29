from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "pakistan_heatwave_data.csv"
YEARS = ["2022", "2023", "2024", "2025"]
# One hue, ordered by year. The newest year stands out most on either background.
YEAR_COLORS = {
    "light": dict(zip(YEARS, ["#e88a86", "#cf4a4e", "#a11f34", "#5e0f22"])),
    "dark": dict(zip(YEARS, ["#8f3340", "#c04a52", "#ec7f7f", "#fbc4c0"])),
}
SURFACE = {"light": "#fbfbfc", "dark": "#17181b"}
LINE = {"light": "#d5d7dc", "dark": "#3b3e45"}

st.set_page_config(page_title="Pakistan Climate Dashboard", layout="wide")
mode = "dark" if st.context.theme.type == "dark" else "light"


@st.cache_data
def load_data():
    return pd.read_csv(DATA, dtype={"Year": str})


def city_chart(data, column, axis_title, unit=""):
    """One row per city, one dot per year, highest city on top."""
    order = data.groupby("City")[column].max().sort_values().index
    spans = data.groupby("City")[column].agg(["min", "max"]).loc[order]
    fig = go.Figure()
    for city, span in spans.iterrows():
        fig.add_shape(type="line", x0=span["min"], x1=span["max"], y0=city, y1=city,
                      line=dict(color=LINE[mode], width=2), layer="below")
    for year, rows in data.groupby("Year"):
        fig.add_scatter(
            x=rows[column], y=rows["City"], name=year, mode="markers",
            marker=dict(size=13, color=YEAR_COLORS[mode][year], line=dict(width=2, color=SURFACE[mode])),
            hovertemplate=f"%{{x:,}}{unit}",
        )
    fig.update_yaxes(categoryorder="array", categoryarray=list(order), showgrid=False)
    fig.update_layout(hovermode="y unified")  # lists all years, so equal values are not hidden
    return finish(fig, axis_title, height=130 + 30 * len(order))


def finish(fig, x_title, y_title=None, height=440):
    fig.update_layout(
        height=height, margin=dict(l=0, r=16, t=40, b=0), showlegend=True,
        legend=dict(orientation="h", x=0, y=1, yanchor="bottom", title=None),
        xaxis_title=x_title, yaxis_title=y_title,
    )
    fig.update_xaxes(gridcolor=LINE[mode], zeroline=False)
    return fig


def report_table(data, column, label):
    reports = data.dropna(subset=[column])[["City", "Year", column]]
    if reports.empty:
        st.info(f"No {label.lower()} recorded for this selection.")
        return
    st.dataframe(reports, hide_index=True, column_config={column: st.column_config.TextColumn(label, width="large")})


df = load_data()

st.title("Pakistan Climate Dashboard")
st.write("Heatwaves in 16 cities and rural regions, 2022 to 2025: heat, health, farming and water.")

city_filter, year_filter = st.columns([3, 2])
cities = city_filter.multiselect("Cities", sorted(df["City"].unique()), placeholder="All cities")
years = year_filter.pills("Years", YEARS, selection_mode="multi", default=YEARS)

if not years:
    st.info("Pick at least one year to see the data.")
    st.stop()

view = df[df["Year"].isin(years) & (df["City"].isin(cities) if cities else True)]
hottest = view.loc[view["Peak_Temp_C"].idxmax()]
longest = view.loc[view["Duration_Days"].idxmax()]

peak, length, deaths, cases = st.columns(4)
peak.metric("Highest peak", f"{hottest['Peak_Temp_C']:.1f}°C")
peak.caption(f"{hottest['City']}, {hottest['Year']}. Average peak {view['Peak_Temp_C'].mean():.1f}°C")
length.metric("Longest heatwave", f"{longest['Duration_Days']} days")
length.caption(f"{longest['City']}, {longest['Year']}")
deaths.metric("Deaths", f"{view['Deaths'].sum():,}")
deaths.caption("Total for this selection")
cases.metric("Heatstroke cases", f"{view['Heatstroke_Cases'].sum():,}")
cases.caption("Total for this selection")

temperature, health, agriculture, water = st.tabs(["Temperature", "Health", "Agriculture", "Water"])

with temperature:
    left, right = st.columns(2, gap="large")
    left.subheader("Peak temperature")
    left.plotly_chart(city_chart(view, "Peak_Temp_C", "Peak temperature (°C)", "°C"))
    right.subheader("Heatwave length")
    right.plotly_chart(city_chart(view, "Duration_Days", "Days", " days"))

    st.subheader("Heat, length and deaths")
    st.caption("Each circle is one city in one year. A bigger circle means more deaths.")
    bubbles = go.Figure()
    largest = max(view["Deaths"].max(), 1)
    for year, rows in view.groupby("Year"):
        bubbles.add_scatter(
            x=rows["Peak_Temp_C"], y=rows["Duration_Days"], name=year, mode="markers",
            customdata=rows[["City", "Deaths"]],
            marker=dict(size=rows["Deaths"], sizemode="area", sizeref=2 * largest / 55**2, sizemin=5,
                        color=YEAR_COLORS[mode][year], line=dict(width=2, color=SURFACE[mode])),
            hovertemplate=f"<b>%{{customdata[0]}}</b>, {year}<br>%{{x}}°C for %{{y}} days"
                          "<br>%{customdata[1]:,} deaths<extra></extra>",
        )
    bubbles.update_layout(legend_itemsizing="constant")
    bubbles.update_yaxes(gridcolor=LINE[mode], zeroline=False)
    st.plotly_chart(finish(bubbles, "Peak temperature (°C)", "Heatwave length (days)"))

with health:
    left, right = st.columns(2, gap="large")
    left.subheader("Deaths")
    left.plotly_chart(city_chart(view, "Deaths", "Deaths"))
    right.subheader("Heatstroke cases")
    right.plotly_chart(city_chart(view, "Heatstroke_Cases", "Cases"))

with agriculture:
    left, right = st.columns(2, gap="large")
    left.subheader("Crop loss")
    left.plotly_chart(city_chart(view, "Agriculture_Loss_pct", "Loss (%)", "%"))
    with right:
        st.subheader("Livestock loss")
        report_table(view, "Livestock_Loss", "Livestock loss")

with water:
    st.subheader("Water shortage")
    report_table(view, "Water_Shortage_Impact", "Water shortage")

with st.expander("All figures for this selection"):
    st.dataframe(view, hide_index=True)
    st.download_button("Download CSV", view.to_csv(index=False), "pakistan_heatwaves.csv", "text/csv")

st.caption(
    "The source reports behind these figures are not recorded with the data. "
    "Check them against the Pakistan Meteorological Department and Health Ministry before citing."
)

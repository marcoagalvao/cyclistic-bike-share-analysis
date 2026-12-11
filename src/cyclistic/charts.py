"""Plotly figures shared by the notebook (rendered as PNG) and the Streamlit app.

Colors: members are blue and casual riders orange in every chart, whatever the
filters, so a reader never has to re-learn the legend.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from cyclistic.config import BIKE_LABELS, DAY_LABELS, RIDER_LABELS

MEMBER_BLUE = "#257de0"
CASUAL_ORANGE = "#f47230"
RIDER_COLORS = {"Member": MEMBER_BLUE, "Casual": CASUAL_ORANGE}
RIDER_ORDER = ["Member", "Casual"]
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"


def _style(fig: go.Figure, title: str | None, yaxis_title: str | None = None, pct: bool = False) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title={"text": title, "x": 0, "xanchor": "left", "font": {"size": 17, "color": TEXT}} if title else None,
        font={"family": FONT, "color": TEXT, "size": 13},
        legend={"title": None, "orientation": "h", "yanchor": "bottom", "y": 1.0, "xanchor": "right", "x": 1},
        margin={"l": 10, "r": 10, "t": 70 if title else 30, "b": 10},
        bargap=0.25,
        bargroupgap=0.08,
        hoverlabel={"font": {"family": FONT}},
    )
    fig.update_xaxes(
        showgrid=False, zeroline=False, linecolor=GRID, tickfont={"color": MUTED}, title_font={"color": MUTED}
    )
    fig.update_yaxes(
        gridcolor=GRID,
        zeroline=False,
        tickfont={"color": MUTED},
        title_text=yaxis_title,
        title_font={"color": MUTED},
        tickformat=".0%" if pct else ",",
    )
    return fig


def _label_riders(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(rider=df["rider_type"].map(RIDER_LABELS))


def hourly_profile(
    by_hour: pd.DataFrame, title: str | None = "When rides start: share of each group's trips by hour"
) -> go.Figure:
    df = _label_riders(by_hour).sort_values("start_hour")
    fig = px.line(
        df,
        x="start_hour",
        y="share",
        color="rider",
        color_discrete_map=RIDER_COLORS,
        category_orders={"rider": RIDER_ORDER},
        markers=True,
        custom_data=["trips"],
    )
    fig.update_traces(
        line={"width": 2.5},
        marker={"size": 7},
        hovertemplate="%{x}:00<br>%{y:.1%} of trips<br>%{customdata[0]:,} trips<extra></extra>",
    )
    fig.update_xaxes(
        title_text="Start hour", tickvals=list(range(0, 24, 3)), ticktext=[f"{h:02d}:00" for h in range(0, 24, 3)]
    )
    return _style(fig, title, "Share of trips", pct=True)


def weekday_profile(
    by_day: pd.DataFrame, title: str | None = "Members ride on weekdays, casual riders on weekends"
) -> go.Figure:
    df = _label_riders(by_day).sort_values("day_of_week")
    df["day"] = df["day_of_week"].map(DAY_LABELS)
    fig = px.bar(
        df,
        x="day",
        y="share",
        color="rider",
        barmode="group",
        color_discrete_map=RIDER_COLORS,
        category_orders={"rider": RIDER_ORDER, "day": list(DAY_LABELS.values())},
        custom_data=["trips"],
    )
    fig.update_traces(
        marker={"cornerradius": 4}, hovertemplate="%{x}<br>%{y:.1%} of trips<br>%{customdata[0]:,} trips<extra></extra>"
    )
    fig.update_xaxes(title_text=None)
    return _style(fig, title, "Share of trips", pct=True)


def monthly_volume(
    by_month: pd.DataFrame, title: str | None = "Casual demand is seasonal: trips per month"
) -> go.Figure:
    df = _label_riders(by_month)
    fig = px.bar(
        df,
        x="month",
        y="trips",
        color="rider",
        barmode="stack",
        color_discrete_map=RIDER_COLORS,
        category_orders={"rider": RIDER_ORDER},
        custom_data=["share_of_month"],
    )
    fig.update_traces(
        marker={"line": {"color": "white", "width": 2}},
        hovertemplate="%{x|%b %Y}<br>%{y:,} trips<br>%{customdata[0]:.0%} of the month<extra></extra>",
    )
    fig.update_xaxes(title_text=None, dtick="M1", tickformat="%b\n%Y")
    return _style(fig, title, "Trips")


def duration_distribution(
    profile: pd.DataFrame, title: str | None = "Casual trips run longer: trip length distribution"
) -> go.Figure:
    df = _label_riders(profile)
    order = ["<5", "5-10", "10-15", "15-20", "20-30", "30-45", "45-60", "60+"]
    fig = px.bar(
        df,
        x="bin_label",
        y="share",
        color="rider",
        barmode="group",
        color_discrete_map=RIDER_COLORS,
        category_orders={"rider": RIDER_ORDER, "bin_label": order},
        custom_data=["trips"],
    )
    fig.update_traces(
        marker={"cornerradius": 4},
        hovertemplate="%{x} min<br>%{y:.1%} of trips<br>%{customdata[0]:,} trips<extra></extra>",
    )
    fig.update_xaxes(title_text="Trip length (minutes)")
    return _style(fig, title, "Share of trips", pct=True)


def bike_mix_chart(mix: pd.DataFrame, title: str | None = "Bike type by rider group") -> go.Figure:
    df = _label_riders(mix)
    df["bike"] = df["rideable_type"].map(BIKE_LABELS).fillna(df["rideable_type"])
    fig = px.bar(
        df,
        x="bike",
        y="share",
        color="rider",
        barmode="group",
        color_discrete_map=RIDER_COLORS,
        category_orders={"rider": RIDER_ORDER},
        custom_data=["trips"],
        text="share",
    )
    fig.update_traces(
        marker={"cornerradius": 4},
        texttemplate="%{text:.0%}",
        textposition="outside",
        textfont={"color": TEXT},
        cliponaxis=False,
        hovertemplate="%{x}<br>%{y:.1%} of trips<br>%{customdata[0]:,} trips<extra></extra>",
    )
    fig.update_xaxes(title_text=None)
    return _style(fig, title, "Share of trips", pct=True)


def top_stations_chart(top: pd.DataFrame, rider: str, title: str | None = None) -> go.Figure:
    df = top.sort_values(rider)
    color = CASUAL_ORANGE if rider == "casual" else MEMBER_BLUE
    fig = go.Figure(
        go.Bar(
            x=df[rider],
            y=df["station_name"],
            orientation="h",
            marker={"color": color, "cornerradius": 4},
            customdata=df[["casual_share"]],
            hovertemplate="%{y}<br>%{x:,} trips<br>%{customdata[0]:.0%} casual<extra></extra>",
        )
    )
    fig = _style(fig, title or f"Top start stations: {RIDER_LABELS[rider].lower()} riders")
    fig.update_xaxes(tickformat=",", showgrid=True, gridcolor=GRID, title_text="Trips")
    fig.update_yaxes(title_text=None, tickformat=None, tickfont={"color": TEXT})
    return fig


def commute_seasonality_chart(
    season: pd.DataFrame, title: str | None = "Casual commute-like trips per month"
) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=season["month"],
            y=season["commute_like_trips"],
            marker={"color": CASUAL_ORANGE, "cornerradius": 4},
            customdata=season[["commute_like_share"]],
            hovertemplate=(
                "%{x|%b %Y}<br>%{y:,} commute-like trips<br>%{customdata[0]:.0%} of casual trips<extra></extra>"
            ),
        )
    )
    fig = _style(fig, title, "Trips")
    fig.update_xaxes(dtick="M1", tickformat="%b\n%Y")
    return fig


def station_map(summary: pd.DataFrame, min_casual_trips: int = 200, title: str | None = None) -> go.Figure:
    """Stations sized by casual trips, colored by the casual share of the station."""
    df = summary[summary["casual"] >= min_casual_trips].copy()
    df = df.sort_values("casual")  # biggest bubbles on top
    fig = px.scatter_map(
        df,
        lat="lat",
        lon="lng",
        size="casual",
        color="casual_share",
        color_continuous_scale=[[0, "#c9dcf3"], [0.5, "#f8b48f"], [1, "#b8400c"]],
        range_color=[0, 1],
        size_max=26,
        zoom=11.4,
        center={"lat": 41.895, "lon": -87.635},
        height=640,
        hover_name="station_name",
        custom_data=["casual", "member", "casual_share"],
        map_style="carto-positron",
    )
    fig.update_traces(
        hovertemplate="<b>%{hovertext}</b><br>Casual trips: %{customdata[0]:,}"
        "<br>Member trips: %{customdata[1]:,}<br>Casual share: %{customdata[2]:.0%}<extra></extra>",
    )
    fig.update_layout(
        coloraxis_colorbar={"title": "Casual<br>share", "tickformat": ".0%", "thickness": 12},
        margin={"l": 0, "r": 0, "t": 40 if title else 0, "b": 0},
        title={"text": title, "x": 0} if title else None,
        font={"family": FONT, "color": TEXT},
    )
    return fig


def station_map_static(summary: pd.DataFrame, min_casual_trips: int = 200, title: str | None = None) -> go.Figure:
    """Tile-free version of ``station_map`` for static export (notebook, README).

    Longitude is scaled by cos(latitude) so distances keep their proportions.
    """
    df = summary[summary["casual"] >= min_casual_trips].sort_values("casual")
    fig = go.Figure(
        go.Scatter(
            x=df["lng"],
            y=df["lat"],
            mode="markers",
            marker={
                "size": df["casual"],
                "sizemode": "area",
                "sizeref": 2.0 * df["casual"].max() / (26**2),
                "sizemin": 2,
                "color": df["casual_share"],
                "colorscale": [[0, "#c9dcf3"], [0.5, "#f8b48f"], [1, "#b8400c"]],
                "cmin": 0,
                "cmax": 1,
                "line": {"color": "white", "width": 0.5},
                "colorbar": {"title": "Casual<br>share", "tickformat": ".0%", "thickness": 12},
            },
            text=df["station_name"],
            hovertemplate="<b>%{text}</b><extra></extra>",
        )
    )
    # Label the busiest stations to the east, over the lake, stacked so they never overlap.
    labelled = df.nlargest(6, "casual").sort_values("lat", ascending=False).reset_index(drop=True)
    for i, row in labelled.iterrows():
        fig.add_annotation(
            x=row["lng"],
            y=row["lat"],
            text=row["station_name"],
            showarrow=True,
            arrowhead=0,
            ax=150,
            ay=-110 + 45 * i,
            xanchor="left",
            font={"size": 12, "color": TEXT},
            arrowcolor=MUTED,
        )
    fig = _style(fig, title)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1 / 0.745)  # cos(41.9 deg)
    fig.update_layout(plot_bgcolor="#f7f7f5")
    return fig


import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Spotify Music Analytics",
    page_icon="🎵",
    layout="wide"
)

# Dashboard heading
st.title("🎵 Spotify Music Analytics")
st.caption("Music Data Engineering Dashboard")

# Connect to database
db_path = Path(__file__).parent / "spotify.db"

if not db_path.exists():
    st.error("spotify.db file not found.")
    st.stop()

with sqlite3.connect(db_path) as conn:
    df = pd.read_sql_query(
        "SELECT * FROM tracks", conn
    )

# Sidebar filters
st.sidebar.title("Dashboard Filters")

genres = st.sidebar.multiselect(
    "Select Music Genres",
    sorted(df["track_genre"].unique())
)

popularity = st.sidebar.slider(
    "Popularity Range",
    0, 100, (0, 100)
)

# Apply filters
if genres:
    df = df[df["track_genre"].isin(genres)]

df = df[df["popularity"].between(
    popularity[0], popularity[1]
)]

if df.empty:
    st.warning("No tracks match your filters.")
    st.stop()

tracks = df.drop_duplicates("track_id")

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tracks", len(tracks))

col2.metric(
    "Artist Credits",
    tracks["artists"].nunique()
)

col3.metric(
    "Music Genres",
    df["track_genre"].nunique()
)

col4.metric(
    "Average Duration",
    f'{tracks["duration_minutes"].mean():.2f} min'
)

st.divider()

# Genre popularity
genre_data = (
    df.groupby("track_genre")["popularity"]
    .mean()
    .nlargest(10)
    .reset_index()
)

fig1 = px.bar(
    genre_data,
    x="track_genre",
    y="popularity",
    title="Top 10 Genres by Popularity",
    color_discrete_sequence=["#1DB954"]
)

# Popularity distribution
fig2 = px.histogram(
    tracks,
    x="popularity",
    nbins=20,
    title="Popularity Distribution",
    color_discrete_sequence=["#1DB954"]
)

left, right = st.columns(2)

left.plotly_chart(fig1)
right.plotly_chart(fig2)

# Energy and danceability
fig3 = px.scatter(
    tracks.sample(min(3000, len(tracks)),
                  random_state=42),
    x="danceability",
    y="energy",
    color="popularity",
    hover_name="track_name",
    title="Energy vs Danceability"
)

st.plotly_chart(fig3)

# Top tracks
st.subheader("Top 10 Popular Tracks")

st.dataframe(
    tracks.nlargest(10, "popularity")[
        ["track_name", "artists", "popularity"]
    ],
    hide_index=True
)

# Dataset explorer
st.subheader("Explore Music Dataset")

st.dataframe(df, hide_index=True)

# Download filtered data
st.download_button(
    "Download Filtered Dataset",
    df.to_csv(index=False),
    file_name="spotify_filtered.csv",
    mime="text/csv"
)

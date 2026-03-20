import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Simulate your JSON data (this would come from your Go API)
json_data = [
    {"topic": "golang", "date": "2026-03-19", "positive_count": 45, "negative_count": 12, "total_mentions": 57},
    {"topic": "duckdb", "date": "2026-03-19", "positive_count": 30, "negative_count": 2, "total_mentions": 32},
    {"topic": "systemd", "date": "2026-03-19", "positive_count": 10, "negative_count": 25, "total_mentions": 35}
]

# 2. Convert JSON to DataFrame
df = pd.DataFrame(json_data)

st.title("Daily Topic Sentiment")

# 3. Create a Grouped Bar Chart using Plotly
fig = px.bar(
    df, 
    x="topic", 
    y=["positive_count", "negative_count"],
    barmode="group",
    title="Sentiment Analysis by Topic",
    labels={"value": "Count", "topic": "Category"},
    color_discrete_map={"positive_count": "#2ecc71", "negative_count": "#e74c3c"}
)

st.plotly_chart(fig, use_container_width=True)

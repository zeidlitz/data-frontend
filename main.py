import streamlit as st
import pandas as pd
import plotly.express as px
from internal.client.client import Client

def main():
    c = Client(host_addr="http://localhost:8051", backend_addr="http://localhost:8080")
    response = c._make_request("daily_topics/2026/03/20", "GET")
    df = pd.DataFrame(response)
    fig = px.bar(
        df, 
        x="Topic", 
        y=["PositiveCount", "NegativeCount", "TotalMentions"],
        barmode="relative",
        title="Daily Topics",
        labels={"value": "Count", "topic": "Category"},
        color_discrete_map={"PositiveCount": "#2ecc71", "NegativeCount": "#e74c3c", "TotalMentions": "#4F47D1"}
    )
    fig.update_layout(title_x=0.5)
    st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()

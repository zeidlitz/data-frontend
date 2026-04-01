import streamlit as st
import plotly.express as px
from datetime import datetime
from internal.client.client import Client
from internal.aggregator.aggregator import Aggregator

def main():
    st.set_page_config(page_title="Topic Tracker", layout="wide")
    c = Client(host_addr="http://localhost:8051", backend_addr="http://localhost:8080")

    selected_date = st.date_input("Select Date", value=datetime.now(), width=105)
    formatted_date = selected_date.strftime('%Y/%m/%d')

    with st.spinner(f"Loading data for {formatted_date}..."):
        try:
            response = c._make_request(f"daily_topics/{formatted_date}", "GET")
            agg = Aggregator(raw_data=response)

            top_pos = agg.get_top_n("PositiveCount", 3)
            top_neg = agg.get_top_n("NegativeCount", 3)

            st.markdown("#### Trending Positive Trends")
            pos_cols = st.columns(3)
            for i, (_, row) in enumerate(top_pos.iterrows()):
                pos_cols[i].metric(
                    label=row["Topic"], 
                    value=int(row["PositiveCount"]), 
                    delta=f"{int(row['TotalMentions'])} total"
                )

            st.markdown("#### Top Negative Trends")
            neg_cols = st.columns(3)
            for i, (_, row) in enumerate(top_neg.iterrows()):
                neg_cols[i].metric(
                    label=row["Topic"], 
                    value=int(row["NegativeCount"]), 
                    delta=f"{int(row['TotalMentions'])} total",
                    delta_color="inverse"
                )

            st.divider()

            st.subheader(f"overview {formatted_date}")
            fig = px.bar(
                agg.df, 
                x="Topic", 
                y=["PositiveCount", "NegativeCount", "TotalMentions"],
                barmode="group",
                color_discrete_map={
                    "PositiveCount": "#2ecc71", 
                    "NegativeCount": "#e74c3c", 
                    "TotalMentions": "#4F47D1"
                }
            )
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"Data not found for {formatted_date}. Error: {e}")

if __name__ == "__main__":
    main()

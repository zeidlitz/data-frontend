import streamlit as st
import plotly.express as px
from datetime import datetime
from internal.client.client import Client
from internal.aggregator.aggregator import Aggregator

def main():
    st.set_page_config(page_title="Social Intel Dashboard", layout="wide")
    
    st.title("Reddit Trends")
    c = Client(host_addr="http://localhost:8051", backend_addr="http://localhost:8080")

    with st.sidebar:
        selected_date = st.date_input("date", value=datetime.now(), width=105)
        formatted_date = selected_date.strftime('%Y/%m/%d')

    with st.spinner(f"aggregating data for {formatted_date}..."):
        try:
            response = c._make_request(f"daily_topics/{formatted_date}", "GET")
            agg = Aggregator(raw_data=response)
            
            if agg.df.empty:
                st.warning(f"No data points found for {formatted_date}.")
                return

            col_pos, col_neg = st.columns(2)
            
            with col_pos:
                st.markdown("### Top 3: Positive Trends")
                p1, p2, p3 = st.columns(3)
                top_p = agg.get_top_n("PositiveCount", 3)
                for i, (_, row) in enumerate(top_p.iterrows()):
                    [p1, p2, p3][i].metric(row["Topic"], int(row["PositiveCount"]), f"{row['PositivityRate']:.1f}% Pos")

            with col_neg:
                st.markdown("### Top 3: Negative Trends")
                n1, n2, n3 = st.columns(3)
                top_n = agg.get_top_n("NegativeCount", 3)
                for i, (_, row) in enumerate(top_n.iterrows()):
                    [n1, n2, n3][i].metric(row["Topic"], int(row["NegativeCount"]), f"{row['NegativityRate']:.1f}% Neg", delta_color="inverse")

            st.divider()

            tab_overview, tab_analysis = st.tabs(["📊 Overview", "🔍 Static Analysis"])

            with tab_overview:
                st.subheader(f"Raw Mentions {formatted_date}")
                fig_main = px.bar(
                    agg.df, x="Topic", y=["PositiveCount", "NegativeCount", "TotalMentions"],
                    barmode="group",
                    color_discrete_map={"PositiveCount": "#2ecc71", "NegativeCount": "#e74c3c", "TotalMentions": "#4F47D1"},
                    template="plotly", height=500
                )
                st.plotly_chart(fig_main, use_container_width=True)

            with tab_analysis:
                col_left, col_right = st.columns([1, 2])
                
                with col_left:
                    st.write("Sentiment Breakdown")
                    totals = agg.get_global_sentiment()
                    fig_pie = px.pie(
                        values=totals.values, names=totals.index, hole=0.5,
                        color=totals.index, color_discrete_map={"PositiveCount": "#2ecc71", "NegativeCount": "#e74c3c"}
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)

                with col_right:
                    st.write("**Volume vs. Positivity**")
                    fig_scatter = px.scatter(
                        agg.df, x="TotalMentions", y="PositivityRate", 
                        size="TotalMentions", color="Topic", hover_name="Topic",
                        labels={"PositivityRate": "Positivity (%)", "TotalMentions": "Volume"}
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)

        except Exception as e:
            st.error(f"Failed to load dashboard. Error: {e}")

if __name__ == "__main__":
    main()

import pandas as pd

class AggregationError(Exception):
    """Custom exception for aggregation-specific failures."""
    pass

class Aggregator:
    def __init__(self, raw_data) -> None:
        """
        Initializes the aggregator with raw data and prepares metrics.
        
        :param raw_data: List of dictionaries or list of lists from the API.
        """
        self.df = pd.DataFrame(raw_data)
        
        if self.df.empty:
            self.df = pd.DataFrame(columns=["Topic", "PositiveCount", "NegativeCount", "TotalMentions"])
            return

        numeric_cols = ["PositiveCount", "NegativeCount", "TotalMentions"]
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)
        
        safe_total = self.df["TotalMentions"].replace(0, 1)
        self.df["PositivityRate"] = (self.df["PositiveCount"] / safe_total) * 100
        self.df["NegativityRate"] = (self.df["NegativeCount"] / safe_total) * 100

    def get_top_n(self, column: str, n: int = 3) -> pd.DataFrame:
        """
        Returns the top N items based on a specific column.
        Useful for KPI trackers (e.g., top 3 positive mentions).
        """
        return self.df.sort_values(by=column, ascending=False).head(n)

    def get_global_sentiment(self) -> pd.Series:
        """
        Returns the total sum of positive vs negative mentions across all topics.
        Used primarily for Pie/Donut charts.
        """
        return self.df[["PositiveCount", "NegativeCount"]].sum()

    def get_summary_stats(self) -> dict:
        """
        Calculates high-level metrics for the dashboard header.
        """
        if self.df.empty:
            return {"total": 0, "avg_pos": 0, "most_active": "N/A"}
            
        return {
            "total": int(self.df["TotalMentions"].sum()),
            "avg_pos": self.df["PositivityRate"].mean(),
            "most_active": self.df.loc[self.df["TotalMentions"].idxmax(), "Topic"]
        }

    def query(self, query_string: str) -> pd.DataFrame:
        """Allows for custom filtering of the data."""
        return self.df.query(query_string)

    def get_topic(self, topic_name: str) -> pd.DataFrame:
        """Retrieves data for a specific topic."""
        return self.df[self.df["Topic"] == topic_name]

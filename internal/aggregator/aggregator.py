import pandas as pd

class Aggregator:
    def __init__(self, raw_data) -> None:
        self.df = pd.DataFrame(raw_data)
        cols = ["PositiveCount", "NegativeCount", "TotalMentions"]
        self.df[cols] = self.df[cols].apply(pd.to_numeric, errors='coerce').fillna(0)
        self._calculate_metrics()

    def _calculate_metrics(self):
        """Internal helper to derive new columns."""
        total = self.df["TotalMentions"].replace(0, 1)
        self.df["PositivityRate"] = (self.df["PositiveCount"] / total) * 100
        self.df["NegativityRate"] = (self.df["NegativeCount"] / total) * 100

    def get_sentiment_distribution(self):
        """Returns the global sum of all sentiments for a Pie chart."""
        return self.df[["PositiveCount", "NegativeCount"]].sum()

    def top_k(self, column: str, k: int=10) -> pd.DataFrame:
        return self.df.sort_values(by=column, ascending=False).head(k)

    def get_summary_stats(self):
        """Returns high-level KPI values."""
        return {
            "total_mentions": self.df["TotalMentions"].sum(),
            "avg_positivity": self.df["PositivityRate"].mean(),
            "most_discussed": self.df.loc[self.df["TotalMentions"].idxmax(), "Topic"] if not self.df.empty else "N/A"
        }

    def get_top_n(self, column: str, n: int = 3):
        """Returns top N rows for a given column."""
        return self.df.sort_values(by=column, ascending=False).head(n)

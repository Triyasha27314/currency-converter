"""Session history and comparable conversion-activity visualization."""
import pandas as pd

COLUMNS = ["Time", "Amount", "From", "To", "Result", "Rate", "Mode", "Rate date"]


class History:
    def __init__(self):
        self.frame = pd.DataFrame(columns=COLUMNS)

    def add(self, **record):
        if set(record) != set(COLUMNS):
            raise ValueError("History record fields do not match schema.")
        self.frame.loc[len(self.frame)] = [record[c] for c in COLUMNS]

    def export(self, path):
        self.frame.to_csv(path, index=False)

    def pair_counts(self):
        # Counts are comparable across currencies; converted monetary amounts are not.
        if self.frame.empty:
            return pd.Series(dtype="int64")
        return (self.frame["From"] + " → " + self.frame["To"]).value_counts()


def make_activity_figure(counts):
    """Produce a chart of counts, which never compares unlike monetary units."""
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator
    fig = Figure(figsize=(7, 4.5), dpi=100, layout="constrained")
    ax = fig.add_subplot()
    ax.bar(counts.index, counts.values, color="#9575cd")
    ax.set_title("Conversions by currency pair")
    ax.set_ylabel("Number of conversions")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.tick_params(axis="x", rotation=35)
    return fig

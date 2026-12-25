class DataAnalyzer:
    """Stores a records table and runs summary and derived-column calculations."""
    def __init__(self, df):
        """Store a copy of the DataFrame so methods do not mutate the caller's table."""
        self.df = df.copy()

    def average_by_continent(self, column, group_by="continent", ignore_zero=True):
        """Return the mean of `column` per group, optionally ignoring zero values."""
        data = self.df.dropna(subset=[group_by, column])
        if ignore_zero:
            data = data[data[column] != 0]
        return data.groupby(group_by)[column].mean()
    
    def add_death_rate(self):
        """Adds a 'death_rate' column (death / cases) and retuns the updated DataFrame."""
        safe_cases = self.df["cases"].where(self.df["cases"] != 0)
        self.df["death_rate"] = self.df["deaths"] / safe_cases
        return self.df
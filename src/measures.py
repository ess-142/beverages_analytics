# src/measures.py
import pandas as pd
import numpy as np

def SUM(df: pd.DataFrame, column: str):
    return df[column].sum()

def SUMX(df: pd.DataFrame, expression):  # expression is a Series or function
    if callable(expression):
        return expression(df).sum()
    return df[expression].sum()

def FILTER(df: pd.DataFrame, filter_func):
    """Returns a filtered DataFrame. filter_func receives df and returns boolean mask."""
    mask = filter_func(df)
    return df[mask]

def CALCULATE(df: pd.DataFrame, expression_func, filter_func=None):
    """Mimic DAX CALCULATE: evaluates expression_func on df possibly after applying filters."""
    if filter_func is not None:
        df2 = FILTER(df, filter_func)
    else:
        df2 = df
    return expression_func(df2)

# Common measures
def total_revenue(df):
    return SUM(df, "revenue")

def total_cost(df):
    return SUM(df, "cost")

def total_profit(df):
    return total_revenue(df) - total_cost(df)

def profit_margin(df):
    rev = total_revenue(df)
    return (total_profit(df) / rev) if rev != 0 else np.nan

def revenue_by_month(df):
    df2 = df.copy()
    df2['month'] = pd.to_datetime(df2['date']).dt.to_period('M').dt.to_timestamp()
    return df2.groupby('month').agg(revenue=('revenue','sum'),
                                     cost=('cost','sum'),
                                     profit=('revenue','sum')).reset_index()

def yoy_change(series):
    """Return percent change vs previous period"""
    return series.pct_change().fillna(0)

def target_comparison(actual, target):
    """Return actual - target and percent."""
    diff = actual - target
    pct = (diff / target) if target != 0 else np.nan
    return diff, pct


from prophet import Prophet
import pandas as pd


def forecast_daily_returns(df, horizon=30):
    model = Prophet(interval_width=0.95)
    model.fit(df.rename(columns={"date": "ds", "count": "y"}))

    future = model.make_future_dataframe(periods=horizon)
    forecast = model.predict(future)

    return forecast.tail(horizon)[["ds", "yhat", "yhat_lower", "yhat_upper"]]

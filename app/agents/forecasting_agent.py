from app.forecasting.dataset import load_daily_returns
from app.forecasting.model import forecast_daily_returns


class ForecastingAgent:
    """
    Read-only agent.
    Produces probabilistic forecasts from historical return data.
    """

    def handle(self, state: dict) -> str:
        df = load_daily_returns()

        if df.empty:
            return "Not enough historical data to generate a forecast yet."

        forecast = forecast_daily_returns(df)

        total_mean = forecast["yhat"].sum()
        lower = forecast["yhat_lower"].sum()
        upper = forecast["yhat_upper"].sum()

        return (
            "📈 **Return Volume Forecast (Next 30 Days)**\n"
            f"- Expected returns: ~{int(total_mean)}\n"
            f"- 95% confidence range: {int(lower)} – {int(upper)}\n\n"
            "_Forecasts are probabilistic and intended for planning, not guarantees._"
        )

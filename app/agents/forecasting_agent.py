from app.forecasting.dataset import load_daily_returns
from app.forecasting.model import forecast_daily_returns

class ForecastingAgent:
    def handle(self, prompt: str):
        df = load_daily_returns()

        if df.empty:
            return "Not enough historical data to generate a forecast yet."

        forecast = forecast_daily_returns(df)

        total_mean = forecast["yhat"].sum()
        lower = forecast["yhat_lower"].sum()
        upper = forecast["yhat_upper"].sum()

        return (
            f"📈 Forecast (next 30 days):\n"
            f"- Expected returns: ~{int(total_mean)}\n"
            f"- 95% confidence range: {int(lower)} – {int(upper)}"
        )

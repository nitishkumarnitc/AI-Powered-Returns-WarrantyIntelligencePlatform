FROM returns-intelligence-platform:base

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

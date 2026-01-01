FROM returns-intelligence-platform:base

CMD ["python", "-m", "app.workers.run_indexer"]

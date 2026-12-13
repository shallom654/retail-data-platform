# Pipeline Runbook

1. Configure database credentials in `.env`.
2. Install dependencies using `requirements.txt`.
3. Run `python -m src.load` to extract and load data.
4. Run `dbt debug` to verify connectivity.
5. Run `dbt run` to build models.
6. Run `dbt test` to validate data.
7. Review logs, watermarks and data quality results.

The source database is read-only. Never commit credentials.
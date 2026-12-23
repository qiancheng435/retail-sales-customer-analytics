.PHONY: all data analysis reports advanced notebooks refresh-notebooks test screenshots
all:
	$(MAKE) data
	$(MAKE) analysis
	$(MAKE) reports
	$(MAKE) notebooks
	$(MAKE) test

data:
	python -m src.download_data
	python -m src.prepare_data

analysis:
	python -m src.run_analysis

advanced: analysis
	python -m src.advanced

reports:
	python -m src.generate_report
	python -m src.advanced
	python -m src.visualization
	python -m src.publication

test:
	python -m pytest -q

notebooks:
	python -m src.notebooks

refresh-notebooks:
	python -m src.notebooks --refresh

screenshots:
	python -m src.screenshots

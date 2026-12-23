.PHONY: advanced all test notebooks screenshots
all:
	python -m src.download_data
	python -m src.prepare_data
	python -m src.run_analysis
	python -m src.generate_report
	python -m src.advanced
	python -m src.visualization
	python -m src.notebooks
	python -m pytest -q

test:
	python -m pytest -q

notebooks:
	python -m src.notebooks

screenshots:
	python -m src.screenshots

advanced:
	python -m src.run_analysis
	python -m src.advanced

.PHONY: refresh-notebooks
refresh-notebooks:
	python -m src.notebooks --refresh

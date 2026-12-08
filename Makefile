VENV	:= .venv
PYTHON	:= $(VENV)/bin/python3
PIP		:= $(PYTHON) -m pip

help:
	@printf "Usage:\n"
	@printf "make help         - Display Makefile commands\n"
	@printf "make install      - Create '.venv' dir and install dependencies\n"
	@printf "make tui          - Start the TUI\n"
	@printf "make describe     - Execute describe.py file\n"
	@printf "make histogram    - Execute histogram.py file\n"
	@printf "make scatter_plot - Execute scatter_plot.py file\n"
	@printf "make pair_plot    - Execute scatter_plot.py file\n"
	@printf "make train        - Execute logreg_train.py file\n"
	@printf "make predict      - Execute logreg_predict.py file\n"
	@printf "make clean        - Clear cache\n"
	@printf "make fclean       - Call 'make clean' and remove models\n"
	@printf "make uninstall    - Call 'make fclean' and remove '.venv'\n"

install:
	@python3 -m venv $(VENV)
	@$(PIP) install -r requirements.txt
	@mkdir -p models

describe:
	@$(PYTHON) -m srcs.describe.describe $(ARGS)

histogram:
	@$(PYTHON) -m srcs.visualization.histogram $(ARGS)

scatter_plot:
	@$(PYTHON) -m srcs.visualization.scatter_plot $(ARGS)

pair_plot:
	@$(PYTHON) -m srcs.visualization.pair_plot $(ARGS)

train:
	@$(PYTHON) -m srcs.logistic_regression.logreg_train $(ARGS)

predict:
	@$(PYTHON) -m srcs.logistic_regression.logreg_predict $(ARGS)

tui:
	@$(PYTHON) -m srcs.tui.main

clean:
	@printf "Cleaning workspace..\033[2m\n\t\033[s"
	@find -type d -name "__pycache__" -prune -printf "\033[u\033[0KRemoving: " -print0 -exec rm -rf -- {} +
	@printf "\033[u\033[0KRemoving: houses.csv"
	@rm -rf houses.csv
	@printf "\033[0m\nWorkspace cleaned !\n"

fclean: clean
	@rm -rf models/*

uninstall: fclean
	@rm -rf .venv

.PHONY: help install tui \
		describe histogram \
		scatter_plot pair_plot \
		train predict clean \
		fclean uninstall

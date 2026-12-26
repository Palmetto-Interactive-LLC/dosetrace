PY = .venv/bin/python
inputs = units sdud partd nadac rxnorm

.PHONY: all check serve capture
all:
	$(PY) data/restore.py --only $(inputs)
	$(PY) run.py
	$(PY) -m unittest
check:
	$(PY) data/restore.py --check --only $(inputs)
	$(PY) -m unittest
serve:
	$(PY) -m http.server 18629 --bind 127.0.0.1 --directory web
capture:
	$(PY) capture.py

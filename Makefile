PORT ?= 18629
PY = work/.venv/bin/python
INPUTS = units sdud partd nadac nadac2025 rxnorm
SYNC = uv pip sync --require-hashes --only-binary :all: --strict

.PHONY: all check serve capture

all: $(PY)
	$(SYNC) --python $(PY) requirements.lock
	$(PY) data/restore.py --only $(INPUTS)
	$(PY) run.py
	$(PY) bundle.py
	$(MAKE) check

$(PY):
	uv venv --python 3.13 work/.venv

check:
	$(PY) data/restore.py --check --only $(INPUTS)
	$(PY) -c 'from catalog import snapshot; snapshot()'
	$(PY) -m unittest
	shasum -a 256 -c checks/outputs.sha256

serve:
	python3 -m http.server $(PORT) --bind 127.0.0.1 --directory web

capture:
	python3 bundle.py
	@test -x work/.capture/bin/python || uv venv --python 3.13 work/.capture
	$(SYNC) --python work/.capture/bin/python capture.lock
	work/.capture/bin/python capture.py

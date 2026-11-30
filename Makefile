PYTHON := .venv/bin/python

.PHONY: run test lint check screens install wheel portable

run:
	./run.sh

test:
	$(PYTHON) -m unittest discover -s tests -v

lint:
	.venv/bin/pyside6-qmllint tinynotes/qml/Main.qml

check:
	./check.sh

screens:
	$(PYTHON) tools/seed_demo.py
	for mode in notes focus board calendar graph palette settings light capture zen english history trash archive new; do \
		$(PYTHON) tools/seed_demo.py >/dev/null; \
		TINYNOTES_DATA=$(CURDIR)/.demo $(PYTHON) tools/shoot.py $$mode; \
	done

install:
	./install.sh

wheel:
	$(PYTHON) -m pip wheel . --no-deps -w dist

portable:
	.venv/bin/pyinstaller packaging/tinynotes.spec --distpath dist --workpath build/pyinstaller --noconfirm

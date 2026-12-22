TEMPLATES := assignment report thesis article letter notes proposal poster presentation cv

.PHONY: all clean check test test-latex doctor gallery install-texmf install-cli export $(TEMPLATES)

all: $(TEMPLATES)

$(TEMPLATES):
	@echo "==> Building template: $@"
	@cd templates/$@ && latexmk -interaction=nonstopmode -halt-on-error main.tex

clean:
	@for t in $(TEMPLATES); do \
		(cd templates/$$t && latexmk -C); \
	done
	@rm -rf _preview

check:
	@python3 scripts/brigid.py check --oleafly

test:
	@python3 -m unittest scripts.test_brigid scripts.test_project_lifecycle -v

test-latex:
	@python3 -m unittest scripts.test_latex -v

doctor:
	@python3 scripts/brigid.py doctor

gallery:
	@python3 scripts/brigid.py gallery

install-texmf:
	@python3 scripts/brigid.py install

install-cli:
	@python3 scripts/brigid.py install --cli

export:
	@python3 scripts/brigid.py new "$(TEMPLATE)" "$(DEST)"

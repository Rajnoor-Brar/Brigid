TEMPLATES := assignment report thesis article letter presentation cv
TEXMFHOME := $(shell kpsewhich -var-value TEXMFHOME)

.PHONY: all clean install-texmf export $(TEMPLATES)

all: $(TEMPLATES)

$(TEMPLATES):
	@echo "==> Building template: $@"
	@cd templates/$@ && latexmk -interaction=nonstopmode -halt-on-error main.tex

clean:
	@for t in $(TEMPLATES); do \
		(cd templates/$$t && latexmk -C); \
	done
	@rm -rf _preview

install-texmf:
	@mkdir -p "$(TEXMFHOME)/tex/latex/brigid"
	@ln -sfn "$(CURDIR)/core" "$(TEXMFHOME)/tex/latex/brigid/core"
	@ln -sfn "$(CURDIR)/assets" "$(TEXMFHOME)/tex/latex/brigid/assets"
	@echo "Linked Brigid core and assets into $(TEXMFHOME)/tex/latex/brigid"

export:
	@./scripts/new-project.sh "$(TEMPLATE)" "$(DEST)"

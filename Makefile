.PHONY: tesi
tesi:
	cd Tesi && TEXPICTS="./build:$${TEXPICTS}:" TEXINPUTS="./build:$${TEXINPUTS}:" latexmk -xelatex -halt-on-error -interaction=nonstopmode -outdir=build main.tex
	cp Tesi/build/main.pdf docs/tesi.pdf

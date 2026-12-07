# LaTeX per compilare la documentazione (docs/widgety.tex), senza installare nulla su Windows.
# TeX Live "medium" ha quasi tutto: manca solo titlesec (titoli colorati e pagina nuova
# a ogni sezione), che si aggiunge qui.
FROM texlive/texlive:latest-medium
RUN tlmgr install titlesec

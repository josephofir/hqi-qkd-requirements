"""Rebuild the supplied vector figures with pdfLaTeX in a temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import shutil
here=Path(__file__).resolve().parent
for i in (1,2,3):
    name='Fig'+str(i)
    with TemporaryDirectory() as folder:
        d=Path(folder)
        shutil.copyfile(here/(name+'.tex'),d/(name+'.tex'))
        wrapper=r"""\documentclass[border=1bp]{standalone}
\usepackage{lmodern,tikz}
\usetikzlibrary{arrows.meta,shapes.geometric,calc}
\begin{document}
\input{"""+name+r""".tex}
\end{document}
"""
        (d/'artwork.tex').write_text(wrapper,encoding='utf8')
        subprocess.run(['pdflatex','-halt-on-error','-interaction=nonstopmode','artwork.tex'],cwd=d,check=True)
        shutil.copyfile(d/'artwork.pdf',here/(name+'.pdf'))

# Editable figures and data checks

These original diagrams use TikZ with embedded Latin Modern fonts and monochrome line work. The source files in this folder reproduce the artwork included with the manuscript.

| Editable source | Vector proof | How to read the figure |
|---|---|---|
| [Fig1.tex](Fig1.tex) | [Figure 1](Fig1.pdf) | The strategic dependency (SD) view identifies two providers of evidence for the adopting organisation. The strategic rationale (SR) excerpt shows how the adopter assesses readiness. |
| [Fig2.tex](Fig2.tex) | [Figure 2](Fig2.pdf) | Each black segment counts explicit links and each grey segment adds contextual links to the same subclass. |
| [Fig3.tex](Fig3.tex) | [Figure 3](Fig3.pdf) | The ovals correspond to the four variables returned by query 08, with N06 marked as a proposed extension. |

Run the following commands from this directory with Python and a TeX installation containing the standalone class, Latin Modern and TikZ.

~~~sh
python check.py
python build.py
~~~

The first command checks the recorded identifiers, source cues, link totals, probe assignments and query bindings. The second command replaces the three local figure PDFs using the corresponding editable sources. The main LaTeX project can also render these sources directly by switching the editable figures flag in main.tex.

The iStar 2.0 language guide supplies the notation for the dependency and rationale model. OpenAI Codex (GPT-6) assisted with layout, the TikZ sources and the executable data checks.

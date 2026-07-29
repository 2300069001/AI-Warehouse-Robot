# Originality Check — Notes (Not a Certified Score)

**No Turnitin/iThenticate or other proprietary plagiarism-detection
database was used or is accessible here.** What follows is a manual
originality check, not an official plagiarism report — don't present the
absence of a hit below as a certified "0% plagiarism" score to an
institution that expects a real Turnitin/iThenticate certificate. For that,
run the PDF through your university's actual plagiarism tool.

## What was checked

Every sentence in `IEEE_Paper.pdf` was composed directly for this paper —
none were copy-pasted from the 18 surveyed sources. To verify no
*accidental* verbatim overlap slipped in, seven distinctive sentences (not
generic academic boilerplate), spanning both the original 3-page draft and
the expanded 6-page version's new sections (related work, bug-discovery
narrative, threats to validity), were searched verbatim on the open web:

1. "under-weights task-distance features relative to coarse idle/battery flags"
2. "a negative result we analyze rather than hide"
3. "turning a negative result into an actionable finding rather than a dead end"
4. "MARL policy achieves 0.144 tasks/step" (the paper's own numeric result)
5. "we found no paper combining... same-conditions MARL-vs-heuristic comparison"
6. "a robot parked at a single-cell graph cut-vertex indefinitely blocked all traffic" (Section VII bug narrative)
7. "the reported gap could partly reflect this specific network initialization rather than a fully general property" (Section VIII, threats to validity)

**Result: no exact-match hits for any of the seven.** Search returned only
topically-related pages (generic advice on reporting negative results,
unrelated deadlock-avoidance patents, unrelated ML-generalization papers),
never the literal phrase — consistent with original composition, not
copying.

## What could still trip a real plagiarism scanner

Turnitin-style tools flag *any* string overlap above a threshold, including
things that are legitimately fine in academic writing:

- **The 18 reference citations themselves** (titles, author names, venue
  names) will match the source papers verbatim, as they should — that's
  what a citation is, not plagiarism. A properly configured scanner
  excludes the bibliography/reference list from its similarity score;
  make sure that setting is on before treating a raw percentage as final.
- **Standard technical terms** ("Proximal Policy Optimization",
  "Manhattan distance", "shortest-path algorithm") will match many other
  papers using the same established terminology — unavoidable and not a
  plagiarism concern.
- **Method-name mentions** (D* Lite, RRT*, SHAP, YOLOv11) will match
  countless other papers that also use these standard, named techniques.

## Recommendation

Run the actual PDF through your institution's Turnitin/iThenticate access
before submission — that's the only tool that can give you a number your
institution will actually accept. Treat this document as evidence the
prose wasn't lifted from a source, not as a substitute for that official
check.

# Source policy

The surveyed project boundary and evidence chronology are recorded in [planning/project-survey.md](../planning/project-survey.md).

## Source categories

1. **Project truth:** only BKMeeting and python-model-test docs surveyed, excluding report(s).
2. **General theory:** books, original/peer-reviewed papers, ONNX standards and official documentation.
3. **Qualcomm claims:** official Qualcomm/ONNX Runtime docs scoped by version plus project evidence for observed project behavior.
4. **Referenced ChatGPT conversation:** pedagogical ordering only, never project truth or support-matrix evidence.

## Claim-level citation rules

- Put a citation at the claim it supports, not only at the end of a chapter. Numeric results, equations attributed to a source, operator/backend support, version compatibility, and project behavior each need claim-level provenance.
- Prefer original papers, standards, official specifications, and vendor/runtime documentation over secondary summaries. A secondary source may aid explanation but must not replace an available primary source for a technical or support claim.
- General mathematical derivations may cite a standard textbook or original paper. Project-specific numbers must cite the project evidence record that owns the measurement, not a general quantization source.
- A referenced conversation may influence sequence, analogy, or exercise design only. It is never evidence for model behavior, Qualcomm support, runtime compatibility, or benchmark results.

## Superseded and bounded evidence

- Superseded evidence may be cited only to explain history, with the superseding record and invalidated boundary stated explicitly. Never combine measurements from different artifact checksums, devices, protocols, or validity periods into one apparent result.
- Every Qualcomm claim must identify the official source, document/software version, and access or publication date. Device claims also state chipset/device, OS, runtime/QAIRT/ONNX Runtime version, and whether execution was compile-time, hosted, model-level Android, or app-level Android evidence.
- Every project performance or quality claim states the model/artifact identity or checksum, job/evidence date, measured boundary, dataset/fixture count, device, provider-placement proof, and known exclusions.
- Observed W8A16 MatMul behavior in this project is not a universal Qualcomm support matrix. Generalization requires current official documentation scoped to the exact backend and version.

## Figures and licensing

Figures are self-created by default. For every external or adapted image, record creator, source URL or publication, license, modification status, and attribution adjacent to the figure or in a dedicated credits section. Do not include an image when redistribution or adaptation rights are unclear.

## Bibliography language

`biblatex` is explicitly mapped from document language `vietnamese` to the bundled English localization with `\DeclareLanguageMapping{vietnamese}{english}` because TeX Live does not provide a Vietnamese `.lbx` file. Vietnamese bibliography titles remain explicit in `main.tex`; revisit the mapping if a maintained Vietnamese localization becomes available.

The bibliography contains the reviewed primary and official sources cited across Chapters 1--11. Any future entry remains subject to the claim-level rules above.

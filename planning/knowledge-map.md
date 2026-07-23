# Knowledge map

The dependency map separates general quantization foundations from project-specific Qualcomm/ASR evidence and quality gates.

```mermaid
flowchart TD
    S["Source policy"] --> T["General theory sources"]
    S --> P["Project truth: 46 surveyed docs"]
    S --> Q["Version-scoped Qualcomm and ONNX Runtime docs"]

    C1["01 · Inference motivation"] --> C2["02 · Number representation"]
    C2 --> C3["03 · Tensor computation"]
    C3 --> C4["04 · Linear quantization"]
    C4 --> C5["05 · Range and granularity"]
    C5 --> C6["06 · Integer inference"]
    C4 --> C7["07 · PTQ and calibration"]
    C5 --> C7
    C6 --> C8["08 · QAT and mixed precision"]
    C7 --> C8
    C6 --> C9["09 · Accelerator constraints"]
    C8 --> C9
    C3 --> C10["10 · ASR quantization"]
    C7 --> C10
    C9 --> C10
    C10 --> C11["11 · Evaluation and deployment decision"]
    C9 --> C11

    T --> C1
    T --> C2
    T --> C3
    T --> C4
    T --> C5
    T --> C6
    T --> C7
    T --> C8
    Q --> C9
    P --> C9
    P --> C10
    P --> C11

    G["terms.csv"] --> A["Terminology and first-use audit"]
    Y["symbols.csv"] --> B["Symbol scope audit"]
    C1 --> G
    C2 --> Y
    C4 --> Y
    C6 --> Y
    C11 --> L["LaTeX build and log audit"]
    A --> L
    B --> L
    E["Canonical numeric examples"] --> C4
    E --> C6
```

The critical reasoning path is: numerical representation → affine mapping → range/granularity → integer execution → training/calibration choices → accelerator constraints → ASR-specific failure modes → evidence-scoped deployment decision.

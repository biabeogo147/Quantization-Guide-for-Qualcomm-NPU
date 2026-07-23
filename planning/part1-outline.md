# Part I outline

## Chapter purposes

1. **Inference và lý do cần quantization** — establish the deployment problem: latency, memory, bandwidth, energy, hardware utilization, and why a smaller numeric representation is a system decision rather than a file-conversion trick.
2. **Biểu diễn số và sai số số học** — build the minimum number-system foundation: real values, floating point, signed integer ranges, rounding, saturation, overflow, underflow, and error propagation.
3. **Tensor và phép tính trong neural network** — connect shapes, layouts, matrix multiplication, convolution, activation, normalization, accumulation, and data movement to inference cost.
4. **Quantization tuyến tính: scale và zero-point** — derive symmetric/asymmetric affine quantization, quantize/dequantize equations, representable ranges, rounding, clamping, and exact numeric examples.
5. **Chọn range, clipping, outlier và granularity** — explain observed ranges, clipping trade-offs, outliers, per-tensor/per-channel/per-group choices, and why granularity affects both error and backend compatibility.
6. **Tính toán integer, accumulator và requantization** — follow an integer operator end to end: zero-point correction, products, wide accumulators, bias scale, overflow limits, fixed-point multiplier, requantization, and saturation.
7. **PTQ, calibration, static và dynamic quantization** — present post-training workflows, representative-data design, observers/range estimators, static versus dynamic activation quantization, validation, and reproducibility.
8. **QAT, fake quantization và mixed precision** — show how training adapts to quantization noise, how fake quantization works, how to locate sensitive layers, and how mixed precision trades quality against execution cost.
9. **Accelerator, backend và ràng buộc Qualcomm** — distinguish model semantics from compiler/runtime support; cover graph partitions, operator/dtype/layout constraints, fallback, EPContext/external data, strict placement evidence, and version-scoped claims.
10. **Quantization cho ASR** — analyze encoder/decoder/joiner, streaming state, sequence length, autoregressive punctuation, quality metrics, calibration data, and why model-invocation speed does not equal end-to-end ASR speed.
11. **Đánh giá và quyết định triển khai** — combine accuracy, latency distribution, startup, memory, power/thermal, placement, provenance, reproducibility, and user-flow acceptance into a defensible deployment decision.

## Required 11-section chapter contract

Every Part I chapter must contain these headings in this order:

1. `Mục tiêu học tập`
2. `Kiến thức tiên quyết`
3. `Vấn đề cần giải quyết`
4. `Khái niệm mới`
5. `Giải thích trực giác`
6. `Giải thích toán học`
7. `Ví dụ số cụ thể`
8. `Trường hợp thường gây hiểu nhầm`
9. `Liên hệ với inference và NPU`
10. `Tóm tắt chương`
11. `Thuật ngữ mới của chương`

The contract is structural, not permission to repeat generic text. Each chapter must define its own learning outcome, prerequisites, mathematical depth, canonical numeric example, misconception, NPU connection, and registry additions. Terms and acronyms use `\FirstTerm` before `\Term` or `\Acronym`; symbols remain unique within their declared scope.

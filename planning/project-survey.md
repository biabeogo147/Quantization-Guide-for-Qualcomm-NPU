# Project survey and access report

## Survey boundary

- Survey date: 2026-07-22.
- Access mode: read-only inspection of maintained documentation in `BKMeeting/docs` and `python-model-test/docs`; no source repository was edited.
- Guide target at survey start: `Quantization Guide for Qualcomm NPU/` existed, was empty, and was not a Git repository.
- Total documents read: 46 — exactly 23 from each repository.
- Explicit exclusion: all of `BKMeeting/docs/report/**` was excluded. It is an immutable/historical report surface in the project plans and is not project truth for this guide. No file from that directory appears in the 46-document inventory.
- This is a documentation survey, not a new benchmark, source-code audit, support-matrix audit, or external-web review.

The workspace directory is named `python-model-test`, while its maintained documents refer to the model owner as `quantized-viet-asr-model`. This record keeps the workspace name when describing access and the canonical project name when describing ownership.

## Documents read: BKMeeting (23)

1. `docs/architecture.md`
2. `docs/getting-started.md`
3. `docs/qdc-appium-benchmark.md`
4. `docs/qualcomm-npu-operations.md`
5. `docs/README.md`
6. `docs/runtime-configuration.md`
7. `docs/source-code-guide.md`
8. `docs/testing.md`
9. `docs/evidence/2026-05-23-streaming-asr-latency.md`
10. `docs/evidence/2026-05-24-model-quantization-and-artifact-refresh.md`
11. `docs/evidence/2026-05-24-realtime-pipeline-and-final-output.md`
12. `docs/evidence/2026-05-25-vpcd-realtime-acceleration.md`
13. `docs/evidence/2026-06-22-qnn-runtime-validation.md`
14. `docs/evidence/2026-07-19-canonical-model-main-app-integration.md`
15. `docs/evidence/README.md`
16. `docs/plans/README.md`
17. `docs/plans/TEMPLATE.md`
18. `docs/plans/active/2026-07-19-main-app-canonical-model-integration.md`
19. `docs/plans/active/README.md`
20. `docs/plans/completed/2026-07-17-current-model-evidence-alignment.md`
21. `docs/plans/completed/2026-07-17-documentation-and-runtime-naming-refactor.md`
22. `docs/plans/completed/2026-07-17-qdc-appium-cpu-npu-benchmark.md`
23. `docs/plans/completed/README.md`

## Documents read: python-model-test (23)

1. `docs/aihub-android-operations.md`
2. `docs/architecture.md`
3. `docs/benchmarking.md`
4. `docs/getting-started.md`
5. `docs/README.md`
6. `docs/source-code-guide.md`
7. `docs/vpcd-recipe.md`
8. `docs/zipformer-recipe.md`
9. `docs/evidence/2026-07-15-vlsp100-quantization-compile.md`
10. `docs/evidence/2026-07-17-qdc-appium-cpu-npu-performance.md`
11. `docs/evidence/2026-07-19-android-model-repository-handoff.md`
12. `docs/evidence/retained-artifacts.json`
13. `docs/plans/TEMPLATE.md`
14. `docs/plans/active/2026-07-19-android-canonical-model-repository.md`
15. `docs/plans/active/README.md`
16. `docs/plans/completed/2026-07-15-agent-working-agreement.md`
17. `docs/plans/completed/2026-07-15-vlsp100-quantization-compile-evaluation.md`
18. `docs/plans/completed/2026-07-16-developer-source-onboarding-docs.md`
19. `docs/plans/completed/2026-07-16-documentation-portability-and-naming.md`
20. `docs/plans/completed/2026-07-17-bkmeeting-document-link-migration.md`
21. `docs/plans/completed/2026-07-17-qdc-appium-cpu-npu-benchmark.md`
22. `docs/plans/completed/2026-07-21-vlsp-benchmark-reproducibility.md`
23. `docs/plans/completed/README.md`

## Evidence-backed current project state

### Ownership and truth boundaries

- `quantized-viet-asr-model` owns preparation, AIMET quantization, graph/shape/scope contracts, Qualcomm AI Hub compile/download validation, artifact identity/provenance, manifest v2, fixtures, and canonical repository materialization.
- BKMeeting owns Android resolution, Gradle surface filtering, ONNX Runtime/QNN provider configuration, strict HTP device validation, UI/runtime orchestration, benchmark execution, and release packaging.
- Local CPU/CUDA evidence can establish graph coverage and output parity, but not Qualcomm HTP execution. AI Hub compile/hosted evidence can establish target acceptance and bounded HTP inference, but not the complete Android app. Strict physical-device evidence is required for Android runtime and user-flow claims.
- A filename, folder name, package success, emulator run, or provider request is not HTP-placement proof. Current project evidence requires strict no-fallback configuration plus observed QNN/HTP profiling and device logs.

### Canonical artifacts and quantization scope

The retained artifact record was produced from a clean rebuild dated 2026-07-16 for Qualcomm AI Runtime 2.45 on the Samsung Galaxy S23 device family.

| Model | Canonical deployment boundary | Quantization scope | Compiled ONNX SHA-256 |
|---|---|---|---|
| Zipformer | `EPContext` encoder ONNX + adjacent `model.bin`; FP32 decoder/joiner/tokens remain support components | 278/278 encoder `MatMul`, signed 8-bit weights and signed 16-bit activations | `8568fdc6902679c5eda866c7ea5ce82a203a2d79a628c8d89d838e353539415d` |
| VPCD | `EPContext` model ONNX + adjacent `model.bin`; tokenizer and autoregressive host loop remain on CPU | 96 encoder `MatMul` quantized; 168 decoder `MatMul` and one language-model-head `MatMul` remain FP32 | `c2886b67e06461ddb9d8ee311afa7ef7bf4c48dc17fc9b27b5f26102a2384cb4` |

Zipformer uses fixed input shape `1×2009×80`. VPCD uses source shape `1×384` and decoder shape `1×64`. The canonical repository contains four artifact identities: FP32 CPU and post-compile QNN HTP for each model. Explicit QDQ is a local benchmark representation only; it is not the canonical AI Hub compile input or Android deployment artifact.

### Local and hosted quality evidence

- Zipformer local VLSP evaluation reports FP32/AIMET transcript parity `100/100`, normalized character error rate `7.183%`, and word error rate `12.490%`. Hosted retained inference reports parity `5/5`.
- VPCD local evaluation reports restored-output parity `100/100`, first-five top-1 agreement `500/500`, edit distance zero, and no early end/collapse. Hosted retained inference reports parity `5/5`.
- These measurements establish their stated quality/host boundaries. They are not Android end-to-end latency or a general punctuation-accuracy claim.

### Current Android model-level benchmark

The newest shared-repository benchmark evidence is QDC job `704740` for Zipformer and `704742` for VPCD on the same Android 14 Snapdragon 8 Gen 2 HDK8550 fingerprint within each comparison. Each representation used three fresh processes, 10 warm-ups, and 100 timed `OrtSession.run()` calls per process.

| Measured boundary | FP32 CPU median | Strict QNN HTP median | CPU/NPU speedup | Scope limit |
|---|---:|---:|---:|---|
| Zipformer encoder | 536.321 ms | 427.413 ms | 1.255× | Encoder only; decoder/joiner are outside timing |
| VPCD model invocation | 2,335.588 ms | 617.943 ms | 3.780× | One fixed-shape invocation; not the full autoregressive loop |

Both comparisons passed their five-fixture quality contracts and recorded strict QNN HTP execution with CPU fallback disabled. These are valid model-level results, not streaming-ASR, punctuation-loop, thermal, battery, startup, or UI benchmarks.

### Main-app state and open gate

Interactive Session `704755` established strict load of the retained compiled checksums and QNN HTP/CDSP execution. The ten-sample main-app instrumentation took `1,126.091 s` on FP32 CPU and `385.502 s` on QNN HTP, an elapsed ratio of about `2.921×` for that full instrumentation run.

However, exact CPU–NPU raw/final parity reached only `8/10`; deterministic mismatches remained for samples 1 and 8. Two NPU runs matched each other `10/10`, which indicates repeatability but does not satisfy the CPU-golden promotion contract. Therefore:

- the model-level HTP benchmark is valid;
- the main-app exact-output gate is not complete;
- the NPU artifact must not be described as promoted by this evidence;
- the active BKMeeting and model-repository plans remain open pending a deliberate model-quality or acceptance-contract decision and the controlled fail-fast gate.

### Repository and packaging contract

- The app and benchmark resolve `model-index.json` plus manifest-v2 component records from one canonical model repository; backend/precision is not inferred from filenames.
- CPU app: FP32 repository in the APK.
- Automated model benchmark: model-free APK plus exactly one model-specific Appium ZIP.
- Main QNN app: AAB/APKS with the NPU repository in an install-time asset pack.
- The post-compile deployment artifact is the adjacent `EPContext ONNX + model.bin` pair, not the plain AIMET `model.onnx` and not a benchmark-only QDQ export.
- Missing components, unsafe paths, checksum mismatches, or requested-provider failures are fail-fast conditions; silent CPU fallback is not acceptable for primary NPU components.

## Conflicts, chronology, and missing information

1. **Stale-staging record versus later handoff.** `BKMeeting/docs/evidence/2026-05-24-model-quantization-and-artifact-refresh.md` records older Android staging bytes as stale relative to the 2026-07-16 clean rebuild. The later 2026-07-19 handoff/integration evidence states that the canonical repository was materialized and benchmarked. For current state, the later checksum-keyed handoff record supersedes the earlier staging delta; the earlier file remains useful history and must not be copied as a current blocker.
2. **Historical three-configuration benchmark versus current two-configuration benchmark.** Jobs `704393`/`704409` include FP32 CPU, benchmark-only QDQ CPU, and NPU. Jobs `704740`/`704742` use the current shared-repository FP32/NPU contract. Both records are valid for their protocols, but only the latter is the current canonical comparison used by the app handoff.
3. **Model-level success versus product gate.** HTP placement and speedup do not imply exact main-app output acceptance. The current project intentionally keeps the plans active at `8/10` rather than weakening the `10/10` contract implicitly.
4. **Runtime versions are observed project facts, not universal support claims.** ONNX Runtime QNN 1.24.3 and Qualcomm runtime/QAIRT 2.45 appear in project evidence. A future guide claim about supported devices, operators, dtypes, SDK combinations, or versions still requires version-scoped official Qualcomm/ONNX Runtime documentation.
5. **Retired performance evidence.** Earlier streaming, VPCD, package-size, and two-sample measurements tied to old bytes are explicitly retired. They may explain design history but cannot support current performance numbers.
6. **Trạng thái tại thời điểm khảo sát:** nguồn lý thuyết bên ngoài chưa được chọn trong giai đoạn chỉ-đọc ban đầu. Sau khi đề cương được phê duyệt, bibliography của Phần I đã được bổ sung bằng bài báo gốc, tài liệu ONNX/ONNX Runtime, AIMET, Qualcomm, NIST và tài liệu feature chính thức theo chính sách ở `references/source-policy.md`.
7. **Referenced ChatGPT conversation unavailable as evidence.** It may inform pedagogical order only. It cannot establish project truth, operator support, device compatibility, or benchmark results.
8. **Trạng thái tại thời điểm scaffold:** chưa có nội dung chương. Sau phê duyệt, 11 chương, hình, glossary và symbol table đã được viết và kiểm định.

## Guidance for later authors

- Attach every project-specific number to its model boundary, artifact checksum or job, device/protocol, and validity limit.
- Keep local, AI Hub, Android model-level, and Android app-level evidence distinct.
- Do not turn the observed W8A16/MatMul recipes into a universal Qualcomm support statement.
- Prefer self-created diagrams. Any external image needs license and attribution.
- Treat the active `8/10` gate as an explicit open decision, not a documentation defect to smooth over.

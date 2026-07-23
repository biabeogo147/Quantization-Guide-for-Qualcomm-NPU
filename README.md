# Quantization Guide for Qualcomm NPU

Dự án LaTeX hoàn chỉnh cho giáo trình quantization gồm 11 chương, từ inference, biểu diễn số và tensor đến PTQ, QAT, ràng buộc accelerator, ASR và quyết định triển khai. Dự án có registry thuật ngữ/ký hiệu, ví dụ số machine-readable, hình TikZ tự tạo, bibliography và các cổng audit.

Điểm biên dịch chính là `main.tex`; PDF sinh tại `build/main.pdf`.

## Prerequisites

- Python 3.11 hoặc mới hơn; các script chỉ dùng Python standard library.
- TeX Live 2025 có `latexmk`, LuaLaTeX và Biber.
- Các package/font được khai báo trong `preamble/packages.tex`, gồm Libertinus, `biblatex`, Listings, TikZ và PGFPlots.

## Một lệnh kiểm tra portable

Từ thư mục gốc dự án:

```text
python scripts/verify_all.py
```

Lệnh mặc định không viết lại generated source. Nó chạy unit tests, generator ở chế độ freshness check, mọi audit, `compileall`, clean LaTeX build, Biber và LaTeX-log audit. Nếu output stale, verification dừng thay vì tự sửa file. Xem trước chính xác các lệnh mà không chạy chúng:

```text
python scripts/verify_all.py --dry-run
```

Khi tác giả chủ đích cập nhật CSV/JSON source, dùng chế độ ghi rồi kiểm tra lại:

```text
python scripts/verify_all.py --update-generated
```

## Build flow chi tiết

Authoring update ghi generated files rồi kiểm tra freshness:

```text
python scripts/generate_glossary.py
python scripts/verify_examples.py
python scripts/generate_glossary.py --check
python scripts/verify_examples.py --check
```

Verification thông thường chỉ dùng `--check`, sau đó chạy audit/build:

```text
python scripts/generate_glossary.py --check
python scripts/verify_examples.py --check
python scripts/audit_terms.py
python scripts/audit_symbols.py
python scripts/audit_chapters.py
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
latexmk -r latexmkrc -outdir=build -C main.tex
latexmk -r latexmkrc -outdir=build main.tex
python scripts/audit_latex_log.py build/main.log
```

Đầu ra LaTeX sinh tự động nằm trong `build/` và không phải source.

## Registry contract

Hai registry chấp nhận đúng ba trạng thái: `draft`, `reviewed`, `approved`.

- Mọi hàng cần `key` duy nhất và đúng số cột theo header.
- `draft` có thể chưa đầy đủ. Khi key đã xuất hiện trong chapter macro, hàng draft phải có `definition_chapter` và `first_use_anchor` hợp lệ.
- Term `reviewed`/`approved` phải điền mọi trường, ngoại trừ `abbreviation` và `example` có thể trống khi không áp dụng.
- Symbol `reviewed`/`approved` phải điền mọi trường; dùng giá trị rõ ràng như `dimensionless` hoặc `none` thay vì để trống khi khái niệm không có đơn vị.
- Generated glossary và symbol table chỉ publish hàng `approved`. Hàng `draft`/`reviewed` vẫn được audit nhưng không xuất hiện trong tài liệu.
- Mỗi key reviewed/approved phải có đúng một `FirstTerm` hoặc `FirstSymbol`, sau anchor trong đúng definition chapter. Mọi `Term`, `Acronym`, hoặc `Symbol` thường phải xuất hiện sau first-use; macro key không đăng ký bị từ chối.
- `latex_symbol` có thể lặp ở các scope khác nhau, nhưng không được trùng trong cùng scope.

`glossary/generated-glossary.tex`, `glossary/generated-symbol-table.tex`, và `examples/generated-values.tex` là output xác định. Không chỉnh tay; dùng generator và `--check` để phát hiện stale output.

## Lệnh đã dùng trên workspace này

Đây chỉ là execution evidence của máy hiện tại, không phải lệnh portable cho người đọc khác:

```text
D:\Anaconda\envs\speech2text\python.exe scripts\verify_all.py
```

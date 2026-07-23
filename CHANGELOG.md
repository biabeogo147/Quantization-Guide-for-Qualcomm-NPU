# Changelog chuẩn hóa giáo trình theo phong cách report

Ngày hoàn tất: 23/07/2026  
Phạm vi: chỉ `Quantization Guide for Qualcomm NPU`; không sửa `BKMeeting` hoặc `python-model-test`.

## Artifact và khả năng phục hồi

- Bản sao nguồn trước khi sửa: `D:\DS-AI\BKMeeting-Research\Quantization Guide for Qualcomm NPU.backup-20260722-052027.zip`.
- Baseline: `build/baseline/main.pdf`, 105 trang Letter; log tại `build/baseline/main.log` và `build/baseline/build-console.txt`.
- PDF cuối: `build/main.pdf`, 93 trang Letter.
- Build kiểm tra độc lập đã được thực hiện bằng helper LaTeX với TeX Live 2025, LuaLaTeX, `latexmk` và Biber; thư mục artifact phụ `build/helper/` đã được xóa sau nghiệm thu.

## Dọn dẹp sau nghiệm thu

- Đã xóa metadata IDE `.idea/`, cache Python `__pycache__/`, `build/helper/`, `build/visual-check/` và các thư mục mirror rỗng trong `build/`.
- Đã xóa các tệp trung gian có thể tái tạo như `.aux`, `.bbl`, `.bcf`, `.blg`, `.fdb_latexmk`, `.fls`, `.lof`, `.lot`, `.run.xml`, `.toc` và các log kiểm tra lặp.
- Giữ `build/main.pdf`, `build/main.log`, `build/final-verification-console.log` và trong `build/baseline/` giữ `main.pdf`, `main.log`, `build-console.txt`.
- Bản ZIP dự phòng bên ngoài project vẫn được giữ nguyên.

## Danh sách đầy đủ tệp đã sửa

### Tệp nội dung và cấu hình

- `README.md`
- `main.tex`
- `frontmatter/titlepage.tex`
- `frontmatter/reading-guide.tex` — đã xóa
- `preamble/packages.tex`
- `preamble/commands.tex`
- `preamble/report-style.tex` — tệp mới
- `planning/part1-outline.md`
- `planning/project-survey.md`
- Toàn bộ 11 tệp trong `chapters/part1/`

### Thuật ngữ, ký hiệu và tệp sinh

- `glossary/symbols.csv`
- `glossary/generated-glossary.tex`
- `glossary/generated-symbol-table.tex`

### Script và kiểm thử

- `scripts/audit_chapters.py`
- `scripts/audit_latex_log.py`
- `scripts/audit_symbols.py`
- `scripts/generate_glossary.py`
- `tests/test_audits.py`
- `tests/test_quality_contracts.py`
- `tests/test_report_contracts.py` — tệp mới

## Thay đổi chi tiết

| Vị trí | Nội dung cũ | Nội dung mới | Lý do sửa |
|---|---|---|---|
| `main.tex:2` | Class `book` dùng cấu hình hai mặt | `\documentclass[11pt,oneside,openany]{book}` | Giữ khổ Letter, bỏ lề đối xứng kiểu gáy và không chèn trang trắng do `openright`. |
| `main.tex:5` | Style phân tán giữa các tệp | Nạp `preamble/report-style.tex` | Tập trung toàn bộ quy tắc report vào một module. |
| `main.tex:13-16` | Có input trang “Hướng dẫn đọc” | Chỉ còn bìa, mục lục, danh sách hình và danh sách bảng | Xóa hoàn toàn front matter không còn được xuất bản. |
| `frontmatter/reading-guide.tex:1-end` | Trang “Hướng dẫn đọc” | Tệp đã xóa | Không chuyển hoặc sao chép nội dung sang nơi khác. |
| `frontmatter/titlepage.tex:3-12` | Tiêu đề cũ, bìa mở rộng NPU, ngày không thống nhất | Tiêu đề `Quantization cho Qualcomm NPU`, phụ đề đã khóa, ngày `22/07/2026`, style `empty` | Đúng nội dung bìa và ngoại lệ page style được yêu cầu. |
| `preamble/packages.tex:1-8` | Font toán chưa được khóa cùng họ với thân bài | Libertinus Serif/Sans/Mono và Libertinus Math qua `fontspec`/`unicode-math` | Đồng nhất typography văn bản và toán học; hai cảnh báo tương thích `mathtools` không liên quan được tắt có chủ đích. |
| `preamble/packages.tex:10-27` | Thiếu nhóm package report dùng chung | Thêm `geometry`, `fancyhdr`, `titlesec`, `setspace`, `caption`, `enumitem`, `ragged2e`, `needspace`, `siunitx` | Cung cấp một hệ thống nhất quán cho lề, heading, caption, danh sách, đơn vị và ngắt trang. |
| `preamble/packages.tex:33-53` | `csquotes` không có quote style tiếng Việt; ngày truy cập lặp và ngắt khoảng trắng | Quote style tiếng Việt, `xurl`, ngày truy cập dạng `(truy cập ngày 22/07/2026)` | Sửa dấu `?` quanh title, cho URL ngắt tự nhiên và chuẩn hóa ngày. |
| `preamble/packages.tex:57-65` | Metadata PDF dùng tiêu đề cũ | Metadata dùng đúng tiêu đề và phụ đề mới | Đồng nhất bìa, bookmark và metadata. |
| `preamble/commands.tex:7-8` | Mỗi chương tự viết nhãn giải thích công thức | Thêm `\FormulaMeaning` và `\FormulaConditions` | Chuẩn hóa typography của 45 nhóm công thức mà không thay đổi nội dung toán học. |
| `preamble/report-style.tex:2-24` | Lề/page spacing chưa tập trung và có khác biệt chẵn/lẻ | Letter, bốn lề 25 mm, `includeheadfoot`, giãn dòng 1.17, caption nhỏ, widow/orphan control, `\raggedbottom` | Giữ khối văn bản ở cùng vị trí trên mọi trang và tăng khả năng đọc. |
| `preamble/report-style.tex:29-40` | TeX Live 2025 phát cảnh báo `Infinite glue shrinkage` ở `longtable` | Áp dụng bản vá tương thích finite-shrink cho `\LT@output` | Loại cảnh báo giả khi bảng dài ngắt trang mà không thay đổi dữ liệu bảng. |
| `preamble/report-style.tex:42-71` | Heading/header/footer chưa thống nhất; `plain` khác trang thường | Heading tập trung; header tên chương căn giữa; footer số trang căn giữa; `plain` giống style `report` | Trang mở đầu chương và trang nội dung có cùng lề, font và vị trí header/footer. |
| `chapters/part1/chapter01-inference-motivation.tex:51-112` | Công thức và biến được giải thích theo nhiều kiểu; số lớn không nhóm | Các công thức size/throughput/speedup theo contract; bảng dùng `\num`; ký hiệu `b_{\text{bit}}`, `T_{\text{elapsed}}`, `T_{\text{old}}`, `T_{\text{new}}`, `\rho` | Làm rõ tham số, đơn vị và loại bỏ tái sử dụng ký hiệu. |
| `chapters/part1/chapter01-inference-motivation.tex:115-134` | Quan niệm sai viết như mệnh đề; có section tự kiểm tra; thuật ngữ lặp định nghĩa | Cặp “Hiểu nhầm/Đính chính”; bỏ section tự kiểm tra; liên kết bảng thuật ngữ | Tránh câu khẳng định gây nhầm và giữ đúng 11 section. |
| `chapters/part1/chapter02-number-representation.tex:24,49-132` | Dùng `n`, `a`, `b`, `L` cho nhiều nghĩa; số INT16 không nhóm | `n_{\text{bit}}`, `r_{\min}`, `r_{\max}`, `N_{\text{level}}`; số lớn được nhóm | Phân biệt độ rộng bit, biên miền và số mức biểu diễn. |
| `chapters/part1/chapter02-number-representation.tex:134-155` | Mục hiểu nhầm chưa có nhãn đính chính; còn tự kiểm tra và danh sách định nghĩa lặp | Dạng cặp rõ ràng; bỏ tự kiểm tra; liên kết glossary | Đồng nhất cấu trúc chương. |
| `chapters/part1/chapter03-tensor-computation.tex:44-124` | `n` vừa là số cột vừa có nghĩa khác; công thức thiếu block tham số thống nhất | Dùng `n_{\text{col}}`, giữ `\mathbf b` cho vector bias; thêm block tham số/ý nghĩa/điều kiện | Tránh xung đột ký hiệu và làm rõ phép nhân ma trận. |
| `chapters/part1/chapter03-tensor-computation.tex:127-148` | Mục hiểu nhầm và phần kết chưa theo report contract | Cặp hiểu nhầm/đính chính; bỏ tự kiểm tra; liên kết glossary | Đồng nhất 11 section. |
| `chapters/part1/chapter04-linear-quantization.tex:28-139` | Công thức affine, zero-point, quantize/dequantize và sai số dùng cách diễn giải không đồng nhất | 45-contract áp dụng cho các equation/align; dùng `\operatorname{round}` và `\operatorname{clip}` | Tách rõ tham số, ý nghĩa, rounding, clipping và điều kiện miền. |
| `chapters/part1/chapter04-linear-quantization.tex:142-163` | Quan niệm sai đứng độc lập; còn tự kiểm tra và định nghĩa lặp | Dạng cặp; xóa tự kiểm tra; liên kết glossary | Giảm khả năng đọc nhầm mệnh đề sai. |
| `chapters/part1/chapter05-range-and-granularity.tex:37-145` | Metric và range dùng ký hiệu có thể xung đột; block công thức phân tán | Ký hiệu phân biệt; MSE/MAE/cosine/SQNR theo cùng contract | So sánh các cách chọn miền trên cùng cấu trúc toán học. |
| `chapters/part1/chapter05-range-and-granularity.tex:148-169` | Mục hiểu nhầm và phần tự kiểm tra cũ | Dạng cặp; bỏ tự kiểm tra; liên kết glossary | Giữ ranh giới kiến thức nhưng thống nhất report. |
| `chapters/part1/chapter06-integer-inference.tex:25-142` | Accumulator dùng `a`, bias vô hướng dùng `b`, số lớn không nhóm | `a_{\text{acc}}`, `b_{\text{bias}}`, `\num` cho bound/INT32; formula contract đầy đủ | Phân biệt accumulator, bias và vector bias; thể hiện overflow risk rõ ràng. |
| `chapters/part1/chapter06-integer-inference.tex:145-166` | Mục hiểu nhầm cũ; còn tự kiểm tra và glossary lặp | Dạng cặp; bỏ tự kiểm tra; liên kết glossary | Đồng nhất bố cục. |
| `chapters/part1/chapter07-ptq-and-calibration.tex:39-112` | Công thức calibration/static/dynamic chưa cùng template | Thêm danh sách tham số, ý nghĩa và điều kiện áp dụng | Tách rõ calibration data, validation và giới hạn estimator. |
| `chapters/part1/chapter07-ptq-and-calibration.tex:115-142` | Quan niệm QDQ/random calibration dễ bị đọc như khẳng định; còn tự kiểm tra | Cặp hiểu nhầm/đính chính; bỏ tự kiểm tra; liên kết glossary | Làm rõ QDQ không tự chứng minh integer execution. |
| `chapters/part1/chapter08-qat-and-mixed-precision.tex:1` | Tên chương không thống nhất với TOC/header | `QAT, fake quantization và mixed precision` | Khóa một tên duy nhất cho trang chương, TOC, header và bookmark. |
| `chapters/part1/chapter08-qat-and-mixed-precision.tex:31-107` | Fake quantization/sensitivity dùng template rời rạc | Formula contract chung và ký hiệu sensitivity phân biệt | Giữ nguyên kỹ thuật nhưng cải thiện khả năng theo dõi công thức. |
| `chapters/part1/chapter08-qat-and-mixed-precision.tex:110-137` | Các hiểu nhầm về STE/QAT/mixed precision viết chưa theo cặp; còn tự kiểm tra | Cặp rõ ràng; bỏ tự kiểm tra; liên kết glossary | Không để quan niệm sai xuất hiện như câu đúng. |
| `chapters/part1/chapter09-accelerator-constraints.tex:37-96` | Latency decomposition dùng đơn vị/cảnh báo dài và thuật ngữ không thống nhất | Block công thức chuẩn, đơn vị “mili giây”, chỉ giữ overflow có ý nghĩa | Làm rõ boundary, partition và transfer cost. |
| `chapters/part1/chapter09-accelerator-constraints.tex:99-137` | “Compile success bằng live NPU execution” và các hiểu nhầm tương tự có thể bị đọc sai; còn tự kiểm tra | Cặp hiểu nhầm/đính chính; bỏ tự kiểm tra; liên kết glossary | Phân biệt compile, placement, provider registration và thực thi HTP thật. |
| `chapters/part1/chapter10-asr-quantization.tex:1` | Tên chương có hai biến thể | `Quantization cho ASR` | Đồng nhất chapter/TOC/header/bookmark. |
| `chapters/part1/chapter10-asr-quantization.tex:41-163` | `L`, `n`, `S` bị tái sử dụng; số mẫu chưa định dạng thống nhất | `L_{\text{frame}}`, `i_{\text{sample}}`, `S_{\text{sub}}`; số lớn dùng nhóm/`\num` | Tách frame length, sample index và substitution count. |
| `chapters/part1/chapter10-asr-quantization.tex:166-195` | Các câu waveform/input graph, WER và speedup encoder là mệnh đề gây nhầm; còn tự kiểm tra | Cặp hiểu nhầm/đính chính; xóa tự kiểm tra; liên kết glossary | Nêu sai lầm như sai lầm và sửa ngay tại chỗ. |
| `chapters/part1/chapter11-evaluation-and-decision.tex:1` | Tên chương có biến thể chứa “debug” | `Đánh giá và quyết định triển khai` | Đồng nhất mọi nơi hiển thị. |
| `chapters/part1/chapter11-evaluation-and-decision.tex:43-162` | Speedup trùng registry, `K` trùng nghĩa, latency dùng “millisecond” | Tái sử dụng `\rho`; dùng `K_{\text{run}}`, `N_{\text{metric}}`; đơn vị “mili giây”; công thức theo contract | Loại nghĩa trùng và thống nhất đơn vị. |
| `chapters/part1/chapter11-evaluation-and-decision.tex:165-207` | Compile/live execution và exact parity được viết dễ gây nhầm; còn tự kiểm tra | Cặp hiểu nhầm/đính chính; xóa tự kiểm tra; liên kết glossary | Phân biệt parity, task quality và bằng chứng placement. |
| `glossary/symbols.csv:4-108` | Các ký hiệu trần `a`, `b`, `K`, `L`, `S`, `n` mang nhiều nghĩa; có hai row speedup | Ánh xạ sang ký hiệu có subscript rõ nghĩa; xóa `benchmark-speedup`; waveform dùng `x[i_{\text{sample}}]` | Bảo đảm một ký hiệu không mang hai nghĩa trong cùng phạm vi. |
| `scripts/generate_glossary.py:47-103` | Bảng dài thiếu label, cột justified tạo khoảng trắng bất thường, footer không lặp | Thêm `chap:glossary`, `chap:symbols`, cột `\RaggedRight`, repeated header/footer | Cho phép liên kết glossary và trình bày ổn định qua nhiều trang. |
| `glossary/generated-glossary.tex:1-172` | Output bảng cũ | Output mới từ registry/generator đã duyệt | Đồng bộ source of truth; không chỉnh tay. |
| `glossary/generated-symbol-table.tex:1-126` | Output bảng ký hiệu cũ và ký hiệu trùng | Output mới với 107 ký hiệu đã audit | Đồng bộ ánh xạ ký hiệu mới. |
| `README.md:1-73` | Giới thiệu còn nhắc phạm vi xuất bản cũ và metadata quy trình | Giới thiệu trung tính; giữ hướng dẫn generator/build cần thiết | Không đưa ghi chú nội bộ vào nội dung xuất bản nhưng vẫn giữ contract bảo trì project. |
| `planning/part1-outline.md:1-15` | 12 section/chương và ba tên chương chưa khóa | 11 section/chương và tên Chương 8, 10, 11 chuẩn | Đồng bộ đề cương với tài liệu đã duyệt. |
| `planning/project-survey.md:1-130` | Ghi chú còn hướng tới phần chưa xuất bản | Diễn đạt trung tính theo phạm vi giáo trình hiện tại | Không bịa hoặc scaffold nội dung ngoài phạm vi. |
| `scripts/audit_chapters.py:12-112` | Audit kỳ vọng 12 section và title cũ | Audit đúng 11 section, 11 chương và ba title chuẩn | Biến yêu cầu cấu trúc thành kiểm tra tự động. |
| `scripts/audit_symbols.py:18-43` | Chưa cấm ký hiệu trần đa nghĩa | Cấm `a`, `b`, `K`, `L`, `S`, `n` trong registry | Ngăn tái xuất hiện xung đột ký hiệu. |
| `scripts/audit_latex_log.py:16-46` | Chưa coi missing glyph hoặc overfull đáng kể là lỗi | Missing character là lỗi; overfull lớn hơn 1 pt là lỗi | Mở rộng tiêu chuẩn chất lượng build. |
| `tests/test_audits.py:201-234` | Chưa có fixture cho missing glyph/overfull | Thêm test đỏ/xanh cho hai loại lỗi | Chứng minh audit mới hoạt động. |
| `tests/test_quality_contracts.py:35-53` | Fixture còn 12 section/title cũ | Fixture 11 section/title chuẩn | Đồng bộ unit test với contract mới. |
| `tests/test_report_contracts.py:1-138` | Không có test report-style | 11 test cho bìa, style, title, cụm cấm, formula, hiểu nhầm, glossary và ký hiệu | Chống hồi quy cho các điều kiện nghiệm thu. |

## Kết quả toán học và ví dụ số

- Không phát hiện lỗi toán học trong kết quả số hiện có.
- 69 ví dụ số được tính lại bằng `scripts/verify_examples.py`; mọi kết quả giữ nguyên.
- Thay đổi chỉ gồm cách trình bày, nhóm chữ số và tên ký hiệu; không thay đổi ý nghĩa kỹ thuật của công thức.

## Kiểm định đã chạy

- `D:\Anaconda\envs\speech2text\python.exe scripts\verify_all.py --update-generated`: đạt.
- 71 unit test: đạt.
- Term audit: 153/153 thuật ngữ đạt.
- Symbol audit: 107/107 ký hiệu đạt.
- Chapter audit: đúng 11 chương, đúng thứ tự và 11 section/chương.
- Formula audit: 45/45 nhóm công thức được đánh số có danh sách tham số và đoạn “Ý nghĩa”.
- LuaLaTeX/Biber build chính và helper build độc lập: đạt.
- `pdftotext`: không còn các cụm bị cấm; ba title Chương 8, 10, 11 đúng trong TOC và nội dung.
- PDF bookmark/metadata được kiểm tra bằng `pypdf`: đúng title/subtitle và ba tên chương chuẩn.
- Render 93/93 trang bằng Poppler và rà soát contact sheet; đã xem full-size bìa, TOC, mọi trang mở đầu chương, cặp chẵn/lẻ, công thức, bảng, glossary, symbol table và bibliography.
- `BKMeeting` và `python-model-test`: Git-clean sau kiểm tra.

## Warning còn lại

Không còn LaTeX error, undefined reference, undefined citation, duplicate label, missing character, overfull box, `Infinite glue shrinkage` hoặc cảnh báo `csquotes`.

`build/main.log` còn năm cảnh báo `Underfull \hbox`:

1. `chapters/part1/chapter07-ptq-and-calibration.tex:136-137`, badness 1796.
2. `glossary/generated-glossary.tex:26`, badness 1348.
3. `glossary/generated-glossary.tex:113`, badness 1424.
4. `glossary/generated-glossary.tex:125`, badness 1082.
5. `glossary/generated-glossary.tex:127-128`, badness 1038.

Các cảnh báo này đến từ thuật ngữ không nên bẻ tùy ý trong cột hẹp/ragged-right hoặc một dòng văn bản có từ ghép kỹ thuật. Rà soát full-size cho thấy không có khoảng trắng giãn bất thường, chữ vượt lề hoặc lỗi bố cục. Chúng được giữ thay vì chèn ngắt từ thủ công làm giảm tính ổn định của nội dung sinh.

## 15 điều kiện nghiệm thu

| # | Điều kiện | Trạng thái | Bằng chứng ngắn |
|---:|---|---|---|
| 1 | Không có LaTeX error | Đạt | `audit_latex_log.py` đạt; build chính và helper đều exit 0. |
| 2 | Không có undefined reference | Đạt | Log audit không có unresolved reference. |
| 3 | Không có undefined citation | Đạt | Biber hoàn tất; log audit không có unresolved citation. |
| 4 | Không còn overfull hbox đáng kể | Đạt | Không có `Overfull` trong log cuối. |
| 5 | Không còn “Hướng dẫn đọc” | Đạt | Tệp/input/TOC/PDF text đều không còn cụm này. |
| 6 | Không còn subsection tự kiểm tra | Đạt | 0 lần xuất hiện; mỗi chương còn đúng 11 section. |
| 7 | Không còn tham chiếu sai tới phần chưa xuất bản | Đạt | PDF text và public-source audit không có cụm bị cấm. |
| 8 | Tên Chương 8, 10, 11 thống nhất | Đạt | Source, TOC, header và bookmark đều dùng tên chuẩn. |
| 9 | Mọi trang nội dung có lề trái/phải bằng nhau | Đạt | `left=25mm`, `right=25mm`, `oneside`; render đã kiểm tra. |
| 10 | Trang chẵn/lẻ có cùng vị trí khối văn bản | Đạt | Không có inner/outer margin; cặp chẵn/lẻ đã rà soát full-size. |
| 11 | Trang mở đầu chương dùng cùng page style | Đạt | `plain` và `report` có cùng header/footer; 11 trang mở đầu đã kiểm tra. |
| 12 | Công thức có danh sách tham số và giải thích văn xuôi | Đạt | Formula audit đạt 45/45 nhóm. |
| 13 | Font toán học và văn bản cùng họ | Đạt | Libertinus Serif + Libertinus Math; font nhúng được xác nhận trong log. |
| 14 | Không còn dấu `?` sai quanh title bibliography | Đạt | `csquotes` tiếng Việt; `pdftotext` và render bibliography đều đúng. |
| 15 | Không còn ký hiệu quan trọng đa nghĩa không phân biệt | Đạt | 107 symbol rows qua audit; ký hiệu trần đa nghĩa bị cấm. |

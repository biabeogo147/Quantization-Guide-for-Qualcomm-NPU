# Quantization Guide for Qualcomm NPU

[Tập II · PDF 1.1](main.pdf) · [Quy chuẩn](AGENTS.md) · [Nhật ký review](reviews/README.md)

Cẩm nang gồm 4 phần, 11 chương và 5 phụ lục. Đọc độc lập hoặc tra cứu Tập I tại docs/report/main.pdf trong bản tích hợp BKMeeting. Dùng Phụ lục A để tìm đúng mục của Report.

## Dựng từ checkout độc lập

Cần Python 3.11+, TeX Live 2025 đầy đủ, LuaLaTeX, Biber, latexmk và Libertinus. Từ thư mục chứa main.tex, chạy trong Bash.

~~~bash
python scripts/verify_all.py
cp build/main.pdf main.pdf
~~~

Chỉ sao chép PDF khi kiểm tra thành công. Lệnh đầu chạy unit tests, kiểm tra ví dụ, thuật ngữ, ký hiệu, cấu trúc chương và log bản dựng. Không cần dữ liệu giọng nói hay SDK. Nếu hệ thống giới hạn thư mục ghi, đặt TEXMFCACHE vào một thư mục cache đã tạo và có quyền ghi.

## Cập nhật tài liệu

- chapters/index.json quy định thứ tự, tiêu đề, label và phần. Các tệp trong figures/part1 là khung LaTeX dùng lại cho nhiều phần.
- Mở nguồn diagrams/*.drawio, xuất PDF cùng tên với Crop. Dùng nhãn tiếng Việt và xem lại ở kích thước in. Khi có thay đổi, gửi trang render cho reviewer phụ trách chương.
- Thay đổi examples/examples.json rồi chạy python scripts/verify_examples.py để sinh lại giá trị. Với ví dụ MatMul, sửa examples/matmul.json và chạy python scripts/matrices.py --write. Kiểm tra độc lập kết quả mong đợi trước khi chấp nhận số mới.
- Nguồn dùng chung v1 được đóng gói theo shared.sha256. Khi cập nhật từ BKMeeting, đồng bộ trước, chạy python scripts/generate_glossary.py rồi kiểm tra lại. Bảng thuật ngữ chỉ xuất dòng approved. Mỗi key có đúng một lần giới thiệu trong chương quy định. Không sửa trực tiếp tệp sinh tự động.
- Sau khi đưa commit Guide lên remote, cập nhật gitlink trong BKMeeting. Người dùng ở repo cha cần chuyển sang nhánh Guide riêng trước khi sửa trong submodule.

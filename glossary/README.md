# Registry review rules

Các file CSV dùng đúng ba trạng thái `draft`, `reviewed`, `approved`.

- Mọi hàng có `key` duy nhất và đúng số cột.
- `draft` có thể chưa đầy đủ; nếu key đã được dùng trong chapter, `definition_chapter` và `first_use_anchor` là bắt buộc.
- Term `reviewed`/`approved` điền mọi trường trừ `abbreviation` và `example` có thể trống khi không áp dụng.
- Symbol `reviewed`/`approved` điền mọi trường; ghi `dimensionless`/`none` khi phù hợp.
- First-use macro phải duy nhất, nằm trong definition chapter, sau label đã khai báo. Ordinary-use macro phải đến sau first-use.
- Chỉ hàng `approved` được publish vào generated glossary/symbol table. Hàng `draft` và `reviewed` không được render.
- Generated `.tex` files do `scripts/generate_glossary.py` sở hữu và phải vượt qua `--check`; verification mặc định không viết lại chúng.

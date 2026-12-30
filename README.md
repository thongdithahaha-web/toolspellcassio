# Tool Spell CASIO fx-580VN X

Công cụ tạo chuỗi phím hiển thị văn bản (bao gồm tiếng Việt có dấu, tối đa 17 ký tự) trên máy tính cầm tay **CASIO fx-580VN X**.

## Cấu trúc thư mục
- `spell_gen.py`: Script sinh chuỗi phím theo 2 luồng:
  - `image1` (mặc định): Chuẩn `woangfong` / `Bá khí` đã kiểm thử chạy trực tiếp trên máy thật `fx-580VN X`.
  - `tool_spell`: Luồng gốc từ `Tool-spell-on-CASIO-fx-580VN_X`.
- `huong_dan_bam.md`: Hướng dẫn bấm chi tiết từng phím cho `linhphungcte<3` (240 phím) và `Lê Kim Lâm` (295 phím).
- `Tool-spell-on-CASIO-fx-580VN_X/`: Bảng mã ký tự (`chars_hex.txt`, `chars_key.txt`, `takechars.txt`) và mã nguồn gốc của **White & AxesMC**.

## Cách sử dụng

```powershell
python .\spell_gen.py --text "Lê Kim Lâm"
python .\spell_gen.py --text "linhphungcte<3"
python .\spell_gen.py --method tool_spell --text "Lê Kim Lâm"
```

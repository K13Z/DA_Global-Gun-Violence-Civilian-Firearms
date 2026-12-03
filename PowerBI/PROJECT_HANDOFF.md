# PROJECT HANDOFF — Power BI Test_gun

**Trạng thái hiện tại (2026-12-03):** Dự án dùng root chung C:\Projects\DA_Global-Gun-Violence-Civilian-Firearms. Tham số Power Query ProjectRoot trỏ tới root này; bốn CSV giữ nguyên tên và thư mục enrichment\processed. TMDL đã được kiểm tra; chưa chạy refresh dữ liệu.

## Đọc trong 60 giây

- **PBIP:** `PowerBI\Test_gun_Analysis.pbip`
- **Report:** `PowerBI\Test_gun_Analysis.Report\definition`
- **Semantic model:** `PowerBI\Test_gun_Analysis.SemanticModel\definition`
- **Ảnh mẫu** nằm trong thư mục Downloads của người dùng. Overview dùng “Bảng điều khiển súng dân sự-1.png”, Ownership dùng “Bảng so sánh quyền sở hữu-4.png”, Trends dùng “Xu hướng tội phạm và dữ liệu-3.png”, Drivers dùng “Bảng điều khiển động lực và lịch sử-2.png”.
- **Đã triển khai** bốn nền trang trí, theme và bố cục cho 48 visual gốc. Hai textbox bổ sung hiển thị chú thích gốc. Ảnh chụp Desktop nằm trong `Exports/Editorial/` cạnh PBIP.
- **Kiểm chứng** 57 JSON theo schema PBIR, theme theo schema Desktop, vị trí visual, hash CSV/model và định nghĩa binding/filter/interaction. Lượt này kiểm hiển thị. Bài thử slicer thuộc lượt trước. Ownership mở với bộ lọc High income.
- **Khác ảnh mẫu** biểu đồ homicide theo vùng vẫn dùng thanh ngang và cho cuộn. Màu chuỗi theo bảng màu biên tập.

## Dữ liệu và luồng

Nguồn: [Kaggle — Global Gun Violence and Civilian Firearms](https://www.kaggle.com/datasets/dhananjayk2609/global-gun-violence-and-civilian-firearms). CSV nằm trong `enrichment\processed\`:

- `civilian_firearms_2017.csv` — ước tính stock/đăng ký theo địa bàn, 2017.
- `country_gun_profile.csv` — hồ sơ quốc gia, vùng, nhóm thu nhập, tọa độ và chỉ số sở hữu; tọa độ không phải điểm án mạng.
- `firearm_homicides_country_year.csv` — số liệu homicide tổng hợp theo quốc gia–năm.
- `homicide_long_run_western_europe.csv` — chuỗi homicide lịch sử theo quốc gia/năm ở Tây Âu.

Power Query dùng `ProjectRoot` ghép với `enrichment\processed\` để nạp CSV bằng `File.Contents`; tên tệp và logic biến đổi được giữ nguyên. Quan hệ và DAX cấp dữ liệu cho report.

**Mốc:** 858.927.397 stock toàn cầu năm 2017; US 393.347.000 (~45,8%); 87,24% chưa đăng ký = 685.376.997/785.598.847 trên 136 địa bàn có dữ liệu phân loại; 2.067/3.120 dòng annual thiếu firearm-homicide count. Đây là mốc từ source review trước; headline đã được đối chiếu trên Desktop. Không gộp hai ước tính stock trong model. Blank là thiếu dữ liệu, zero báo cáo vẫn là zero. Rate dùng bản ghi reporting khớp ở tử số/mẫu số. So sánh chỉ mang tính mô tả.

## Bàn giao thiết kế

Hướng mockup: **Editorial Crime Research**, 16:9; canvas `#F5F1E8`, card `#FFFDF8`, chữ `#1F2937`, chữ phụ `#6B7280`, burgundy `#8C1D18`, charcoal `#374151`, bronze `#C58B55`, xanh dịu `#4B6A4F`, viền `#D6D3D1`.

PBIP là chuẩn nội dung cho chart/KPI/slicer/bảng/cột/số liệu/đơn vị/filter/interaction; mockup chỉ định hướng layout, font, màu, trang trí. Nếu khác nhau, giữ nội dung phân tích PBIP. Không chép lỗi **“auns per 100”** hoặc các mảng xanh sáng trong mockup.

| Trang | Giữ từ PBIP | Hướng mockup | Cần kiểm tra |
|---|---|---|---|
| Overview | Ranking, KPI, homicide theo vùng, scorecard, Region slicer | Masthead/emblem và chart focal | 7 vùng, highlight US, units, trang mở đầu |
| Ownership Paradox | So sánh ownership/rate, populations, KPI/slicer | Paired comparison/rule, coverage | Đơn vị/peer scope; benchmark cố định và selection động |
| Trends & Shockwaves | Trend năm, year slicer, count/rate | Timeline và coverage note | Filter năm; blank khác zero |
| Drivers & History | Series lịch sử, comparison panels, scopes | Timeline rule, tách panel | Kỳ/địa lý/đơn vị; wording mô tả |

**Ưu tiên mới nhất:** giữ toàn bộ visuals phân tích ở cả bốn trang. Đề xuất cũ bỏ/gộp visual đã hết hiệu lực.

## Quy tắc cho AI tiếp quản

- Bắt đầu từ trạng thái và checkpoint; mở đúng file kế tiếp.
- Sau mỗi bước độc lập, cập nhật file một dòng: `YYYY-MM-DD HH:mm | Việc → kết quả | File/trang | Đã kiểm/chưa kiểm | Tiếp: …`
- Trạng thái đầu file luôn mới. Không dán JSON/DAX/log dài hoặc lặp brief. Quá 10 dòng thì gộp việc cũ đã xong; giữ lỗi mở và quyết định còn hiệu lực.
- Khi hạn mức NGÀY đáng tin cậy còn ≤10%, hoặc người dùng báo `CHECKPOINT 10%`, dừng việc mới; lưu trạng thái an toàn và ghi `DAILY STOP`: bước xong, file đổi, phần dở, kiểm tra thiếu, đúng một hành động tiếp. Lưu, báo checkpoint và kết thúc.
- Nếu không thấy hạn mức ngày, ghi điều đó một lần; không suy đoán từ chat/tin nhắn/token. Tiếp tục checkpoint ngắn.

## Checkpoint

2026-12-02 14:36 | Tạo handoff, xác nhận đường dẫn PBIP/report/model và SourceFolder | `PowerBI\PROJECT_HANDOFF.md` | Đã kiểm đường dẫn; mockup mới chưa có trong workspace | Tiếp: redesign bốn trang theo 4 mockup đính kèm.

2026-12-02 15:11 | Hoàn tất thiết kế và đối chiếu với bản gốc | Bốn trang, theme, assets | Đã kiểm schema và hiển thị Desktop | Tiếp: xem ảnh bàn giao trong Exports/Editorial.

### Sửa PBIR — 2026-12-03

- Sao lưu trước khi sửa tại `PowerBI/Backups/PBIP-repair-20261202-164125/`. Desktop báo không có thay đổi chưa lưu trước khi reload.
- `definition/report.json`: đồng bộ ba tham chiếu với tệp `TestGunTheme.json`. `visuals/34be421db380571fa9ee/visual.json` (Ownership Paradox): `Details` → `Category`, `Legend` → `Series`, bỏ màu mặc định riêng của scatter để legend dùng màu theo khu vực. Đối chiếu diff và SHA-256: đúng hai tệp PBIR thay đổi, 82 tệp còn lại khớp, gồm slicer đã khôi phục từng byte, theme, model và CSV.
- CLI 0.5.0 có mạng: từ **4 lỗi / 7 cảnh báo** xuống **1 lỗi / 6 cảnh báo**. Bốn lỗi gốc và cảnh báo thiếu grouping đã hết. Lỗi còn lại là `PBIR_THEME_FILE_NAME_MISMATCH`: CLI đòi tên nội bộ có đuôi `.json`, trong khi phạm vi yêu cầu giữ nguyên `TestGunTheme`. Desktop hiển thị theme sau reload. Không kết luận đã qua validation.
- Bridge reload và chụp bốn trang vào `Repair_Verification/Saved/` (từ gốc workspace). Scatter có các điểm theo quốc gia, legend nhiều màu; slicer thử `High income` và `All`, median 11.5 và 5.4. Dữ liệu `Show as a table` ở `All` khớp DAX chỉ đọc sau làm tròn cho Antigua and Barbuda, Argentina, Brazil và Colombia (X, Y, kích thước). Brazil chỉ thuộc `All`; US thuộc `High income` và vẫn có điểm ở cả hai ảnh quan sát. Người dùng tự xác nhận lại trong Desktop. Phiên mở có thể còn giữ `All` trong bộ nhớ từ lần thử; bản PBIP trên đĩa giữ lựa chọn ban đầu `High income`.
- Cảnh báo **Critical đối với xác nhận schema**: CLI không tải được `report/3.4.0` và `visualContainer/2.15.0` (hai cảnh báo riêng). Giữ nguyên phiên bản schema.
- Cảnh báo **Recommended Fix nếu có cắt chữ hoặc cuộn**: bốn textbox dưới ngưỡng chiều cao của CLI — tiêu đề Ownership 52/54 px, chú thích Ownership 29/34 px, tiêu đề Trends 53/54 px, chú thích Trends 29/34 px (thực tế/ngưỡng). Kiểm bằng mắt trước khi chỉnh. Cảnh báo **Safe to Ignore: không còn mục riêng**, vì cảnh báo grouping cũ đã hết.
- Quy tắc thao tác từ xa mới nằm trong `Agent.md` ở gốc workspace.

2026-12-03 08:37 | Hoàn tất đối chiếu diff và ghi nhật ký sửa PBIR | Hai định nghĩa PBIR và Agent.md | Đã kiểm checksum, còn giới hạn schema | Tiếp: người dùng tự xem lại scatter trong Desktop.

## Quy trình hai máy

1. Clone/mở repo tại `C:\Projects\DA_Global-Gun-Violence-Civilian-Firearms` trên cả hai máy; giữ nguyên cấu trúc thư mục.
2. Mở `PowerBI\Test_gun_Analysis.pbip` trong Power BI Desktop.
3. Trước khi đóng hoặc đồng bộ, kiểm tra Power Query không còn thay đổi chưa áp dụng; chọn **Close & Apply** nếu có chỉnh sửa cần giữ.
4. Chọn **Home → Refresh** để nạp bốn CSV từ `enrichment\processed\`; xác nhận refresh hoàn tất trong Desktop.
5. Lưu PBIP/TMDL về repo, xem `git diff`, rồi đồng bộ bằng Git. Không đưa CSV nguồn vào commit nếu không chủ ý cập nhật dữ liệu.

ProjectRoot phải dùng cùng một root trên hai máy. Nếu làm việc ở vị trí khác, cập nhật tham số text này trước khi refresh.

2026-12-03 | Chuẩn hóa root dùng chung, cập nhật một tham số Power Query và đường dẫn bốn truy vấn CSV; ghi quy trình hai máy | TMDL, Agent.md, PROJECT_HANDOFF.md | TMDL tải thành công; chưa chạy refresh; Desktop đóng | Tiếp: mở PBIP, xác nhận không có thay đổi query chờ áp dụng, rồi refresh thủ công.

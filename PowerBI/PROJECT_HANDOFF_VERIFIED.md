# PROJECT_HANDOFF — Global Gun Violence and Civilian Firearms

**Chốt kiểm tra ngày 04/12/2026, giờ Việt Nam.** Bốn CSV đã xử lý có trên đĩa. Đối chiếu trực tiếp xác nhận 130 tỷ lệ mới. Model đã được chuẩn hóa đường dẫn. **Đã xác minh full refresh trên Desktop lúc 14:17 ngày 04/12/2026 (giờ Việt Nam).** DAX trên model đang chạy khớp với CSV. Xem mục H để biết bằng chứng và giới hạn.

Quy ước bằng chứng: **Kiểm tra** = đọc hoặc chạy công cụ trong đợt audit này. **Lịch sử** = kết quả công cụ, checkpoint hoặc commit trước đó. **Người dùng** = yêu cầu hoặc thông tin thiết bị do người dùng cung cấp. **Chưa xác minh** = thiếu bằng chứng cho đúng máy, phiên hoặc phiên bản dữ liệu.

## A. Mục tiêu, phạm vi và kiến trúc

Phân tích mô tả mức sở hữu súng dân sự năm 2017, homicide theo quốc gia–năm và chuỗi lịch sử Tây Âu. Dự án gồm báo cáo Power BI Desktop, semantic model, CSV nguồn và pipeline bổ sung dữ liệu có truy xuất nguồn. Kết quả mong muốn là mở cùng PBIP trên hai máy, refresh từ cùng cấu trúc thư mục và đọc đúng đơn vị, kỳ, phạm vi địa lý của từng chỉ số.

- Bốn CSV Kaggle ở root → script Python đối chiếu nguồn đã lưu trong cache → bốn CSV cùng tên tại `enrichment/processed/` → Power Query Import → model → bốn trang PBIR. Refresh thông thường chỉ đọc snapshot đã xử lý. Chạy script là thao tác tạo lại snapshot.
- Model gồm DimCountry, DimRegion, DimYear, FactCivilianFirearms2017, FactHomicidesAnnual, FactEuropeLongRun và Key Measures. Giữ 7 bảng, 45 measures, 5 relationships. Bốn trang gồm Overview, Ownership Paradox, Trends & Shockwaves và Drivers & History, tổng cộng 50 định nghĩa visual ở lần kiểm kê.
- Giữ DAX, schema, transformations và thiết kế Editorial Crime Research 16:9. Mockup định hướng bố cục. PBIP quyết định nội dung, units, filters và interactions. Giữ blank cho thiếu dữ liệu và zero cho số 0 quan sát được. Rate tổng hợp dùng tử số và mẫu số cùng phạm vi reporting. Tọa độ trong hồ sơ đại diện quốc gia. Tránh cộng hai ước tính stock hoặc suy ra quan hệ nhân quả.

## B. Môi trường và đường dẫn

| Mục | Thông tin và phạm vi xác nhận |
| --- | --- |
| Thiết bị | Người dùng xác định laptop cá nhân i7 và desktop văn phòng i5. Phiên audit dùng Windows, registry ghi build 26300. Chưa kiểm tra trực tiếp cấu hình máy thứ hai. |
| Root dự án thực | `C:\Projects\DA_Global-Gun-Violence-Civilian-Firearms`. Mọi đường dẫn tương đối trong báo cáo tính từ đây. Root cũ theo lịch sử là `C:\Users\nguye\Downloads\Testing_Antigravity\Test_gun`. |
| Workspace phiên audit | `C:\Users\nguye\OneDrive\Tài liệu\ChatGPT\DA_Global-Gun-Violence-Civilian-Firearms` chỉ thấy mục .git khi kiểm kê trước audit. Thư mục chứa CSV và PBIP là root C:\Projects bên trên. Quyền ghi mặc định của phiên thuộc workspace OneDrive. |
| Điểm mở | `PowerBI/Test_gun_Analysis.pbip` liên kết tương đối tới report, rồi tới semantic model. `ProjectRoot` là tham số Power Query Text duy nhất, mang giá trị root thực, không có dấu gạch chéo cuối. Năm partition đọc bốn CSV trong enrichment/processed. |
| Remote | Git origin fetch/push trỏ đến GitHub K13Z/DA_Global-Gun-Violence-Civilian-Firearms. Trạng thái refs trong mục E lấy từ máy cục bộ. Quyền push, tài khoản Fabric và quyền trên máy i5 chưa kiểm thử. |

## C. Nhật ký thực hiện

| Giai đoạn | Công việc | Phương pháp và quyết định | Kết quả | Trạng thái |
| --- | --- | --- | --- | --- |
| Khởi tạo, trước 02/12 | Dựng phân tích từ bộ Kaggle | Tách fact/dimension, DAX và report. Người dùng định hướng, Antigravity dựng project, Copilot review, Codex chỉnh report theo bàn giao cũ. | PBIP phân tích ownership, homicide và lịch sử | Lịch sử, chưa xác định ngày bắt đầu |
| 02/12 | Hoàn thiện trình bày bốn trang | Giữ 48 visual gốc, thêm 2 textbox chú thích, theme và nền. Giữ thanh ngang cuộn cho homicide theo vùng. | Ảnh Desktop trong PowerBI/Exports/Editorial | Lịch sử |
| 02–03/12 | Sửa scatter và theme | Backup, sửa Details thành Category, Legend thành Series và ba tham chiếu theme. Kiểm diff/hash, Bridge reload và chụp 4 trang. | Đúng 2 tệp PBIR thuộc lần sửa. Scatter có điểm quốc gia, legend theo vùng. Slicer High income/All cho median 11.5/5.4 trong bài thử đó. | Đã thử trên phiên trước enrichment, còn lỗi CLI ở mục F |
| 03/12 | Lập baseline và bổ sung dữ liệu 2013–2022 | Lưu ZIP, thống kê thiếu theo ISO3–năm. Sàng lọc số nạn nhân toàn quốc, mọi tuổi/giới. Giữ bản ghi có đơn vị, cơ chế và mẫu số phù hợp. Ghi riêng xung đột. | Snapshot, log từng giá trị, danh sách thiếu. Kết quả định lượng ở mục H. | Đã có sản phẩm trên đĩa |
| 03/12 | Chuẩn hóa hai máy | Giữ lineage của tham số, đổi SourceFolder thành ProjectRoot, cập nhật query order và đường dẫn thư mục ở 5 bảng. Python đã dùng đường dẫn theo `__file__`. | Modeling MCP nạp lại 7/45/5. Git ghi nhận commit 8cef648. | TMDL đã kiểm tra, refresh còn mở |
| 04/12 | Bàn giao Git | Commit 6809ff1 bổ sung hướng dẫn, merge PR #1 thành cd9364b. | Có quy trình sử dụng feature branch | Xác nhận từ Git |
| 04/12 | Audit hiện trạng | So sánh CSV trước/sau theo khóa, kiểm log, checksum, CLI, file và Git. | Định lượng enrichment và phân biệt kiểm tra Desktop cũ với snapshot hiện tại | Hoàn tất kiểm tra offline |

## D. Kiểm kê công cụ

| Thành phần | Phiên bản | Chức năng | Trạng thái và bằng chứng |
| --- | --- | --- | --- |
| Power BI Desktop | 2.160.1151.0 (Windows package) | Mở PBIP, áp dụng M, refresh | Lịch sử mở và render thành công. Đã mở đúng PBIP và xác minh version qua đường dẫn tiến trình. |
| Desktop Bridge | Chưa xác minh version | Reload, screenshot, kiểm tra tương tác | Đã dùng trong lần sửa PBIR. Ảnh lưu ở Repair_Verification/Saved. Bridge hiện đã kết nối và chụp đủ bốn trang sau refresh. |
| Power BI Modeling MCP | Chưa xác minh version server | Đọc model offline bằng ConnectFolder, liệt kê named expressions | Log lần chuẩn hóa xác nhận nạp model và một expression ProjectRoot. Công cụ có trong phiên audit. Đã kết nối Desktop live, gửi Full refresh và truy vấn DAX trên cùng phiên. |
| Plugin powerbi-authoring | Catalog phiên audit 0.3.24, phiên trước 0.3.23 | Skills semantic-model-authoring và powerbi-report-cli | Phiên bản plugin tách biệt với phiên bản CLI. Hai workflow đã được dùng cho model/report trong lịch sử. |
| powerbi-report-author | 0.5.0 | Validate PBIR | Cài đặt và chạy được qua launcher .cmd. Kết quả thực tế ở mục F. |
| Git / Node.js | 2.56.1.windows.1 / v24.18.0 | Quản lý phiên bản / runtime CLI | Đã lấy version. Git đọc refs và trạng thái, CLI thực thi được. |
| Python, pandas, pypdf | Chưa xác minh version | Trích dữ liệu, kiểm checksum, tạo snapshot offline | Có python.exe và mã nguồn sử dụng thư viện. Có sản phẩm lần chạy trước. Audit không chạy lại pipeline ghi file. |
| VS Code / MCP config | Không kiểm kê version | Môi trường làm việc | Có .vscode/settings.json. Sự hiện diện file không xác nhận kết nối MCP hoặc quyền truy cập dịch vụ. |
| GitHub, Fabric API, Power BI Service | Phụ thuộc tài khoản | Remote Git, triển khai/refresh online | Có bằng chứng merge PR trong Git. Chưa kiểm thử xác thực API, publish, gateway hoặc refresh Service. Dự án vận hành cục bộ. |

## E. File, cấu hình, backup và Git

| Đường dẫn | Chức năng và thay đổi đã biết |
| --- | --- |
| Bốn CSV ở root | Baseline Kaggle gồm civilian_firearms_2017.csv, country_gun_profile.csv, firearm_homicides_country_year.csv, homicide_long_run_western_europe.csv. Giữ để đối chiếu. |
| enrichment/processed/ | Bốn CSV đầu vào thực của model. Bản annual và profile chứa kết quả enrichment. |
| enrichment/sources.py, enrich.py, cache/, SOURCE_REGISTRY.csv | Parser theo nguồn, pipeline, bản nguồn ghim và manifest URL/version/checksum/phương pháp. |
| enrichment/BASELINE_GAPS.csv, COUNTRY_YEARS.csv, ENRICHMENT_LOG.csv | Khoảng trống ban đầu, kết quả theo quốc gia–năm và audit trail từng metric với source_id, record_id, đơn vị và phép biến đổi. |
| enrichment/STAGING_AND_CONFLICTS.csv, UNRESOLVED.csv, QUALITY.json, RESEARCH_STATE.json | Ứng viên/xung đột, danh sách còn thiếu, kết quả QA và checkpoint đã đối chiếu với snapshot. |
| PowerBI/Test_gun_Analysis.SemanticModel/definition/ | expressions.tmdl, model.tmdl và tables/{DimCountry,DimRegion,FactCivilianFirearms2017,FactEuropeLongRun,FactHomicidesAnnual}.tmdl là 7 file đổi khi chuẩn hóa. relationships.tmdl và Key Measures.tmdl lưu quan hệ và measures. |
| PowerBI/Test_gun_Analysis.Report/ | definition/report.json, StaticResources/RegisteredResources/TestGunTheme.json, definition/pages/ và visuals/*/visual.json. Scatter đã sửa ở visual 34be421db380571fa9ee. |
| PowerBI/Test_gun_Analysis_report.pbix | Bản PBIX đã có. Dùng PBIP làm điểm tiếp tục công việc. |
| PowerBI/Backups/, PowerBI/Exports/, Repair_Verification/Saved/ | Có thư mục PBIP-repair-20261202-164125 và hai ZIP pre-enrichment-20261203.zip, enrichment-user-save-20261203.zip. Có ảnh bản thiết kế và ảnh kiểm tra sau sửa. Chưa thử phục hồi ZIP trong lượt này. |
| Agent.md, GIT_WORKFLOW.md, CODEX_ROOT_UPDATE.md | Quy tắc thao tác, quy trình Git và ghi chú root. Handoff cũ ở PowerBI/PROJECT_HANDOFF.md là nguồn lịch sử cho báo cáo này. |

**Git trước khi ghi bàn giao:** main và ref cục bộ origin/main cùng ở cd9364b (merge PR #1 từ feature/git-workflow). Commit eab24fb ghi nhận khởi tạo; 3c18d2e sửa tên gitignore; 8cef648 ghi chuẩn hóa đường dẫn. Working tree có thay đổi sẵn ở `PowerBI/Test_gun_Analysis.Report/definition/pages/pages.json`: activePageName chuyển từ trang Trends sang Ownership, pageOrder giữ nguyên. `CODEX_ROOT_UPDATE.md` chưa được track. Chưa xác minh PR khác hoặc thay đổi mới trên server. Không có bằng chứng để quy kết ai đổi trang mở đầu. Audit chỉ ghi tài liệu này, không stage/commit/push hoặc xóa file dự án.

## F. Vấn đề và phương án xử lý

| Vấn đề | Nguyên nhân hoặc giới hạn | Đã thử và kết quả | Xử lý tiếp |
| --- | --- | --- | --- |
| CLI validate chưa đạt | Tên nội bộ TestGunTheme và tham chiếu TestGunTheme.json không khớp theo CLI | Trước sửa 4 lỗi/7 cảnh báo. Audit xác nhận CLI 0.5.0 chạy được, đính chính nhận định trước rằng CLI không khả dụng. Trong sandbox 1 lỗi/13 cảnh báo. Khi cho phép tải schema ngoài sandbox còn 1 lỗi/6 cảnh báo: theme, 4 textbox thấp, 2 schema không tải được. | Giữ nguyên thiết kế theo phạm vi. Khi kiểm giao diện xem clipping/scroll và theme. Schema report/3.4.0, visualContainer/2.15.0 vẫn chưa được xác nhận đầy đủ ở lần kiểm lịch sử. |
| Refresh bản enrichment | Audit trước chỉ kiểm tra offline | Đã xử lý bằng Full refresh qua Modeling MCP trên Desktop. Kết quả cụ thể tại H. | Chỉ kiểm lại khi đổi máy, đổi nguồn hoặc đổi model. |
| Checkpoint nghiên cứu | Trạng thái Phase B đã cũ | Đã đồng bộ RESEARCH_STATE.json với snapshot và kiểm theo khóa ISO3–năm | Hoàn tất rà nguồn đã đăng ký. |
| Rà ứng viên | 2470 dòng staging, 19 tổ hợp lý do | Đã đối chiếu toàn bộ khóa và lý do. 5 quốc gia–năm có số nạn nhân GVD/WHO khác nhau. 49 rate đã nhận có count giữ trống. | Trong 1.373 khoảng trống rate, 1175 có ứng viên bị giữ lại, 198 không có ứng viên staging. Mở lại khi có bằng chứng phù hợp. |
| Kiểm tra Git trong sandbox báo lỗi work tree | Lệnh đọc refs được nhưng status thất bại trong ngữ cảnh sandbox | Kiểm tra chỉ đọc ngoài sandbox thành công, kết quả ở E | Chọn đúng root và kiểm quyền trước khi sửa. |

## G. Quy tắc vận hành

1. Bắt đầu bằng xác nhận root, branch, remote và phạm vi diff. Bảo vệ thay đổi sẵn có. Đồng bộ main bằng fast-forward và làm việc trên feature branch theo GIT_WORKFLOW.md khi thực hiện nhiệm vụ chỉnh sửa. Commit, push, PR theo yêu cầu người dùng.
2. Ưu tiên Modeling MCP, Report CLI, Desktop Bridge và đọc file. Computer Use, mouse/keyboard automation, điều khiển foreground hoặc thay đổi MCP riêng từng máy cần sự cho phép rõ ràng. Không cài lại công cụ, tạo PBIX dư hoặc đưa credentials vào log.
3. Trước reload, sync hoặc chỉnh model, kiểm tra unsaved edits và pending Power Query. Nếu có thay đổi chưa áp dụng, dừng để người dùng quyết định. Bảo vệ CSV gốc, backup, DAX, schema, relationships, visual definitions và thiết kế.
4. Sau bước có ý nghĩa, ghi một checkpoint ngắn gồm thời điểm, việc/kết quả, file, phần đã kiểm và bước tiếp. Gộp khi quá 10 dòng. Không lặp phép thử thành công nếu artifact không đổi; chỉ thử lại lỗi khi có bằng chứng hoặc điều kiện mới. Khi người dùng báo CHECKPOINT 10% hoặc hạn mức ngày đáng tin cậy còn ≤10%, ghi DAILY STOP với đúng một bước tiếp. Không suy đoán quota.

## H. Kết quả thực tế và việc tiếp theo

| Chỉ số | Trước → sau | Mức xác nhận |
| --- | --- | --- |
| Dòng annual | 3.120 → 3.144 | Đếm trực tiếp hai CSV. Một phần giá trị mới điền vào dòng đã tồn tại. |
| Quốc gia–năm có rate, 2013–2022 | 667 → 797 trên 2.170 khả năng (217 hồ sơ × 10 năm) | QUALITY.json và đối chiếu trực tiếp 130 khóa mới trong CSV với giá trị ở ENRICHMENT_LOG: 0 sai lệch. |
| Khoảng trống rate | 1.503 → 1.373 | Bù 8,65% số thiếu ban đầu. UNRESOLVED có 1.373 dòng. Đây là tỷ lệ lấp khoảng trống, không phải phần trăm hoàn thành toàn dự án. |
| Nguồn bổ sung rate | GVD 111, WHO 13, UNODC 5, Uganda Police Force 2022 đóng góp 1 | QUALITY.json. Audit kiểm SHA-256 của 20 đầu vào có hash trong registry, tất cả khớp. |
| Số nạn nhân | 81 giá trị bổ sung, còn 2.010 dòng annual thiếu count | Đếm 81 mục firearm_homicides trong log. Số thiếu lấy từ QUALITY.json. |
| Hồ sơ có cả ownership và rate trung bình | 96 → 119 trên 217 | Tổng theo nhóm thu nhập trong QUALITY.json. Sau bổ sung lần lượt High 65, Low 2, Lower middle 12, Upper middle 40. |

**Refresh đã xác minh.** Phiên Desktop mới mở từ PBIP chuẩn có ProjectRoot đúng root ở B. Modeling MCP gửi RefreshWithXMLA loại Full. INFO.PARTITIONS() trả về đủ 7 partition có RefreshedTime ngày 04/12 lúc 07:17:58 UTC (14:17:58 giờ Việt Nam). DAX trên cùng kết nối trả 3.144 dòng FactHomicidesAnnual, 797 giá trị Firearm Homicide Rate khác blank với Year từ 2013 đến 2022, và 2.010 dòng thiếu Firearm Homicides toàn bảng. Đây là kết quả trong phiên Desktop live. Chưa kiểm việc lưu cache rồi mở lại hoặc refresh trên i5.

**Đã kiểm tra hiển thị sau refresh.** Bridge nhận duy nhất phiên Desktop 28432, chụp 4/4 trang thành công. Overview đang lọc East Asia & Pacific. Ownership đặt các slicer ở All, hiển thị scatter theo vùng, median 5.4 và 119/217 hồ sơ. Trends ghi 2.010/3.144 dòng thiếu count. Drivers hiển thị đủ KPI và chuỗi Tây Âu. Bốn textbox tiêu đề/chú thích trên Ownership và Trends đọc được trọn ở kích thước chụp. Một số nhãn trục và legend rút gọn bằng dấu ba chấm. Bằng chứng là trạng thái live có thay đổi chưa lưu. Ảnh ở %TEMP%/pbireview-95e3c6c9-5d4b-42ba-9b18-5b7d9c89aa9e/. Kết quả CLI riêng ở F.

**Chỉnh tay trên trang Ownership Paradox (người dùng xác nhận):** Người dùng đã kéo chỉnh khung thẻ KPI ngoài cùng bên phải ở hàng trên, “HIGH-INCOME NON-LAC MEDIAN / PER 100K” (giá trị 0.13 trong ảnh), để tiêu đề hiển thị đủ chữ. Khi chỉnh bố cục sau này, giữ khung theo bản người dùng đã chỉnh và kiểm tra lại tiêu đề ở chế độ xem báo cáo. Chưa đối chiếu kích thước này với PBIR trên đĩa.

**Dữ liệu còn thiếu.** 1.373 trường hợp trong UNRESOLVED là phạm vi nghiên cứu nguồn tiếp theo, tách biệt với kết quả refresh. Chỉ bổ sung khi có nguồn đáp ứng tiêu chí ở A và C.

## I. Tài liệu tham khảo

- [Repository GitHub](https://github.com/K13Z/DA_Global-Gun-Violence-Civilian-Firearms) · [PR #1](https://github.com/K13Z/DA_Global-Gun-Violence-Civilian-Firearms/pull/1) · [Bộ dữ liệu gốc trên Kaggle](https://www.kaggle.com/datasets/dhananjayk2609/global-gun-violence-and-civilian-firearms).
- Nguồn nghiên cứu, phiên bản, URL chính thức, ngày lấy và phương pháp theo từng nguồn nằm trong `enrichment/SOURCE_REGISTRY.csv`. Dùng record_id trong log để lần ngược tới cache.
- Hướng dẫn kỹ thuật Microsoft: [Power BI Desktop projects](https://learn.microsoft.com/power-bi/developer/projects/projects-overview), [semantic model folder](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset), [TMDL](https://learn.microsoft.com/analysis-services/tmdl/tmdl-overview). Bằng chứng của lần chạy là file và log cục bộ.

## AI HANDOFF INSTRUCTIONS

Kế thừa snapshot và kết quả live đã kiểm ở H. Giữ nguyên ProjectRoot, tiêu chí chọn nguồn và các thay đổi Git của người dùng. Kiểm tra render trên phiên hiện tại đã hoàn tất. Desktop báo có thay đổi chưa lưu tại thời điểm kiểm tra; người dùng xác nhận đã lưu/đóng và không còn thay đổi chưa lưu hoặc Power Query chưa áp dụng trước khi đồng bộ ngày 04/12/2026. Không yêu cầu người dùng thực hiện lại full refresh chỉ để xác nhận cùng snapshot. Chỉ coi các lỗi validator đã xử lý khi có kết quả chạy mới chứng minh.

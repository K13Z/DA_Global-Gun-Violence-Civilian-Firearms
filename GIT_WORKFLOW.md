# Quy trình Git cho người dùng và AI Agent

Áp dụng cho mọi nhiệm vụ chỉnh sửa dự án, dù thực hiện thủ công hay bằng Codex, Cursor, GitHub Copilot hoặc AI Agent khác. Chỉ thực hiện commit, push và tạo Pull Request khi được yêu cầu hoặc quyền hạn của môi trường cho phép.

## 1. Kiểm tra trước mỗi nhiệm vụ

Chạy tại thư mục dự án:

```bash
git rev-parse --show-toplevel
git remote -v
git branch --show-current
git status --short --branch
```

Xác nhận đúng repository, `origin`, nhánh hiện tại và các thay đổi đang có. Kiểm tra tóm tắt và chỉ xem diff liên quan đến nhiệm vụ để tiết kiệm thời gian:

```bash
git diff --stat
git diff -- duong-dan/file-lien-quan
```

Diff không hiển thị file chưa được Git theo dõi; dùng `git status` để nhận biết chúng. Không đọc hoặc đưa vào ngữ cảnh toàn bộ diff lớn nếu chỉ một phần liên quan.

**Bảo vệ thay đổi có sẵn:** Không ghi đè, xóa, stash, stage, commit hoặc đưa thay đổi có sẵn của người dùng vào nhiệm vụ khi chưa được phép. Nếu working tree không sạch, xác định thay đổi nào thuộc nhiệm vụ; nếu không thể tách an toàn, dừng và hỏi người dùng trước khi chuyển nhánh hoặc đồng bộ. Không tự ý dùng `git reset --hard`, `git clean -fd`, `git checkout -- <file>` hay lệnh phá hủy tương tự.

Với Power BI, trước khi đồng bộ hoặc thao tác có thể ảnh hưởng tệp, xác nhận trong Power BI Desktop không có chỉnh sửa chưa lưu hoặc Power Query chưa áp dụng. Nếu không thể kiểm tra, nêu rõ điều đó và không giả định đã an toàn. Chỉ sửa semantic model, PBIP/TMDL, dữ liệu nguồn hoặc cache cục bộ khi nằm trong phạm vi nhiệm vụ; không commit dữ liệu CSV nguồn nếu chưa được yêu cầu.

## 2. Đồng bộ `main` và tạo nhánh nhiệm vụ

Khi working tree sạch và đã xác nhận đúng remote, đồng bộ `main` trước khi bắt đầu nhiệm vụ mới:

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

Tạo một feature branch riêng cho nhiệm vụ:

```bash
git switch -c feature/mo-ta-cong-viec
```

Dùng tên ngắn gọn, không dấu, ví dụ `feature/update-report`. Trước khi tạo, kiểm tra nhánh tương ứng đã tồn tại chưa. Nếu đã có nhánh của chính nhiệm vụ này, tiếp tục dùng nhánh đó; không tạo nhánh trùng. Không tự ý rebase nhánh đã chia sẻ hoặc force push. Nếu đồng bộ không thể fast-forward, dừng và hỏi trước khi xử lý tiếp.

## 3. Kiểm tra, kiểm thử và commit

Sau khi chỉnh sửa:

1. Chạy kiểm thử phù hợp với chức năng đã sửa và xem kết quả thực tế.
2. Xem trạng thái, thống kê và chỉ các diff liên quan:

```bash
git status --short --branch
git diff --stat
git diff -- duong-dan/file-lien-quan
```

3. Chỉ stage file thuộc nhiệm vụ; không dùng `git add .` khi chưa kiểm tra toàn bộ danh sách:

```bash
git add duong-dan/file-can-commit
git diff --cached --stat
git diff --cached -- duong-dan/file-lien-quan
git diff --cached --check
```

Trước khi commit, xác nhận staged diff chỉ gồm thay đổi được phép. Không đưa credentials, API keys, cache, file tạm, dữ liệu ngoài phạm vi hoặc thay đổi có sẵn của người dùng vào commit. Nếu kiểm thử lỗi, diff không rõ ràng hoặc phát hiện nội dung nhạy cảm, dừng lại để xử lý; không báo hoàn tất.

Khi commit được cho phép:

```bash
git commit -m "Mo ta ngan gon thay doi"
```

## 4. Push và Pull Request

Chỉ push feature branch, không push trực tiếp lên `main`. Khi được phép, push lần đầu bằng:

```bash
git push -u origin feature/mo-ta-cong-viec
```

Các lần push tiếp theo:

```bash
git push
```

Không force push. Tạo Pull Request vào `main` khi có công cụ và quyền phù hợp; nếu không có, cung cấp tên/link nhánh và hướng dẫn người dùng tạo PR. Không tự merge PR nếu chưa được cho phép.

Sau khi PR đã được xác nhận merge, cập nhật `main`:

```bash
git switch main
git pull --ff-only origin main
```

Chỉ chuyển nhánh khi việc đó không làm mất hoặc ảnh hưởng thay đổi chưa commit. Không lặp lại thao tác Git đã hoàn thành trong cùng nhiệm vụ nếu trạng thái repository không thay đổi.

## 5. Báo cáo kết quả

Kiểm chứng trạng thái cuối trước khi báo cáo:

```bash
git status --short --branch
git rev-parse --short HEAD
```

Ghi ngắn gọn: branch, commit hash (nếu có), trạng thái push, PR (nếu có), kiểm thử đã chạy và công việc chưa hoàn thành. Chỉ báo commit/push/PR/merge thành công khi đã xác minh kết quả thực tế; nêu rõ mọi bước chưa thể thực hiện.

# 1. Nhật ký quyết định

## 1.1. Cách ghi

1.1.1. Mỗi quyết định là một mục cấp 2, sắp theo thứ tự thời gian.

1.1.2. Mỗi mục ghi ngày, nội dung quyết định và lý do.

## 1.2. 2026-11-23: Khởi tạo dự án

1.2.1. Dự án là Chrome extension dùng Manifest V3.

1.2.2. Hỗ trợ Chrome và Edge bản mới nhất.

1.2.3. Cài đặt bằng Load unpacked từ source local.

1.2.4. Extension phải đọc ghi được file local.

1.2.5. Tài liệu viết tiếng Việt. Code, comment, docstring viết tiếng Anh.

1.2.6. Ngôn ngữ code giới hạn ở TypeScript, JavaScript, Python, Shell, Bash.

1.2.6.1. Lý do là người dùng cần review được toàn bộ code.

## 1.3. 2026-11-23: Định hướng chức năng và kỹ thuật

1.3.1. Chức năng chính là ghi chú và bookmark theo chủ đề khi duyệt web.

1.3.1.1. Chủ đề chưa có thì tạo mới ngay tại chỗ.

1.3.2. Dữ liệu lưu dạng text hoặc YAML trong một thư mục workspace riêng.

1.3.3. Giao diện chính là side panel.

1.3.4. Giai đoạn đầu dùng File System Access API để truy cập workspace.

1.3.4.1. Lý do là không cần cài thêm gì ngoài extension.

1.3.4.2. Lớp lưu trữ tách thành interface để có thể thêm native host sau.

1.3.5. Dùng TypeScript và Vite, không dùng UI framework.

1.3.5.1. Lý do là code gọn, dễ review, vẫn có kiểm tra kiểu và bundle thư viện npm.

1.3.6. Có `README.md` và tài liệu riêng cho môi trường và cài đặt.

## 1.4. 2026-11-23: Git

1.4.1. Dùng git với remote `https://github.com/ntphat691/notiz.git`.

1.4.2. Claude chỉ được commit, không được push.

1.4.3. Việc chặn push gồm ba lớp.

1.4.3.1. Push URL của `origin` đặt thành `PUSH_DISABLED`.

1.4.3.2. Hook `.git/hooks/pre-push` luôn trả lỗi.

1.4.3.3. `.claude/settings.json` cấm lệnh `git push` và `git remote set-url`.

1.4.4. Người dùng tự push sau khi review. Cách push nằm ở `07-moi-truong-cai-dat.md`.

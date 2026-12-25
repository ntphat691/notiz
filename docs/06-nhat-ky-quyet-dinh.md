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

1.3.4.1. Quyết định này đã được thay bằng mục 1.5.1.

1.3.5. Dùng TypeScript và Vite, không dùng UI framework.

1.3.5.1. Lý do là code gọn, dễ review, vẫn có kiểm tra kiểu và bundle thư viện npm.

1.3.6. Có `README.md` và tài liệu riêng cho môi trường và cài đặt.

## 1.4. 2026-11-23: Git

1.4.1. Dùng git với remote `https://github.com/ntphat691/notiz.git`.

1.4.2. Claude chỉ được commit, không được push.

1.4.3. Các lớp chặn push bằng kỹ thuật đã gỡ ngày 2026-12-25.

1.4.3.1. Lý do là chúng chặn cả lệnh push của người dùng.

1.4.3.2. Việc Claude không push nay dựa vào quy tắc trong `CLAUDE.md` mục 1.5.2.

1.4.3.3. `.claude/settings.json` vẫn cấm Claude chạy `git remote set-url`.

1.4.4. Người dùng tự push sau khi review. Cách push nằm ở `07-moi-truong-cai-dat.md`.

## 1.5. 2026-11-23: Native host, dữ liệu và công cụ

1.5.1. Dùng Native Messaging với host viết bằng Python để truy cập workspace.

1.5.1.1. Lý do là người dùng muốn truy cập workspace tự động, không phải cấp lại quyền.

1.5.1.2. Host chỉ dùng thư viện chuẩn Python và chỉ truy cập trong workspace.

1.5.2. Đồng ý cấu trúc workspace: mỗi chủ đề là một thư mục có `topic.yaml`.

1.5.3. Chủ đề được lồng nhau.

1.5.4. Có index để tìm kiếm nhanh, lưu ở `.notiz/index.json`.

1.5.5. Ghi chú dạng markdown, có kèm URL và tiêu đề trang nguồn.

1.5.6. Hỗ trợ lưu ảnh vào workspace. Nguồn ảnh cụ thể chưa chốt.

1.5.7. Workspace là nơi lưu trữ chính.

1.5.7.1. Không ghi bookmark vào thanh bookmark của trình duyệt.

1.5.7.2. Bookmark trình duyệt được quét để nhập vào workspace, rồi xóa khỏi trình duyệt.

1.5.8. Có menu chuột phải và phím tắt.

1.5.9. Trình quản lý gói là `npm`.

1.5.9.1. Lý do là có sẵn cùng Node.js, phổ biến nhất, người review không cần cài thêm.

1.5.9.2. Dự án nhỏ nên ưu điểm tốc độ và dung lượng của `pnpm` không đáng kể.

## 1.6. 2026-11-23: Ảnh, bookmark, menu và workspace

1.6.1. Cho phép file `.cmd` để khởi chạy native host trên Windows.

1.6.1.1. Lý do là Windows không cho trình duyệt chạy trực tiếp file `.py`.

1.6.2. Workspace mặc định đặt ở `D:\notiz-workspace`.

1.6.3. Ảnh chỉ lấy từ clipboard hoặc chụp vùng tự chọn.

1.6.3.1. Nhờ vậy không cần quyền `<all_urls>`.

1.6.4. Không lưu đoạn văn bản bôi đen trên trang.

1.6.5. Tên file ghi chú theo dạng `YYYY-MM-DD-<slug>`.

1.6.6. Nhập bookmark từ trình duyệt theo ba quy tắc.

1.6.6.1. Thư mục bookmark chuyển thành chủ đề cùng tên.

1.6.6.2. Bookmark trùng URL được đánh dấu. Người dùng chọn bỏ qua, gộp, hoặc vẫn thêm cho từng mục.

1.6.6.3. Xóa khỏi trình duyệt là bước riêng, cần người dùng xác nhận.

1.6.7. Menu chuột phải gom vào một nhóm cha `notiz`, có icon extension.

1.6.7.1. Menu con hiện tên các chủ đề dùng gần đây.

1.6.8. Phím tắt gồm: mở side panel, lưu nhanh trang, chụp vùng.

## 1.7. 2026-11-23: Ngôn ngữ, định dạng ghi chú, tìm kiếm

1.7.1. Windows batch (`.cmd`) được đưa vào danh sách ngôn ngữ cho phép.

1.7.1.1. Thay cho cách coi `.cmd` là ngoại lệ ở mục 1.6.1.

1.7.2. Ghi chú giữ định dạng `.md` có front matter YAML.

1.7.2.1. Lý do là phân tích dễ như YAML thuần, lại hiển thị và sửa tay tốt hơn.

1.7.3. Tìm kiếm trên tất cả các trường có thể của chủ đề, bookmark và ghi chú.

1.7.4. Giao diện mặc định tiếng Anh, có hỗ trợ tiếng Việt.

1.7.5. Workspace không cần quản lý bằng git.

# 1. Môi trường và cài đặt

## 1.1. Yêu cầu phần mềm

1.1.1. Node.js bản LTS, từ 22 trở lên.

1.1.1.1. Máy hiện tại đang có Node.js `v22.12.0` và npm `10.9.0`.

1.1.2. Python 3.12 trở lên. Bắt buộc vì native host viết bằng Python.

1.1.2.1. Máy hiện tại đang có Python `3.12.10`.

1.1.3. Git và Git Bash.

1.1.3.1. Máy hiện tại đang có git `2.47.0`.

1.1.4. Chrome hoặc Edge bản mới nhất.

## 1.2. Cài đặt môi trường phát triển

1.2.1. Phần này sẽ hoàn thiện khi có `package.json`.

1.2.2. Các bước dự kiến như sau.

```bash
# Install dependencies
npm install

# Build once into dist/
npm run build

# Rebuild automatically on file changes
npm run dev
```

## 1.3. Cài extension vào trình duyệt

1.3.1. Build dự án để tạo thư mục `dist/`.

1.3.2. Mở trang quản lý extension.

1.3.2.1. Chrome: `chrome://extensions`.

1.3.2.2. Edge: `edge://extensions`.

1.3.3. Bật "Developer mode".

1.3.4. Bấm "Load unpacked" rồi chọn thư mục `dist/`.

1.3.5. Sau mỗi lần build lại, bấm nút reload của extension trên trang quản lý.

## 1.4. Cài native host

1.4.1. Native host cần cài một lần trên mỗi máy.

1.4.2. Phần này sẽ hoàn thiện khi có script cài đặt. Các bước dự kiến như sau.

```bash
# Register the Python host for Chrome and Edge (current user only)
bash scripts/install-native-host.sh

# Remove the registration
bash scripts/uninstall-native-host.sh
```

1.4.3. Script ghi registry cho user hiện tại. Không cần quyền Administrator.

1.4.4. Workspace mặc định là `D:\notiz-workspace`.

1.4.4.1. Có thể đổi sang ổ hoặc thư mục khác trong file cấu hình của host.

1.4.4.1. Host tự tạo thư mục này nếu chưa có.

1.4.5. Sau khi cài host, bấm reload extension trên trang quản lý extension.

## 1.5. Git

1.5.1. Repo local đã gắn remote `origin` tới `https://github.com/ntphat691/notiz.git`.

1.5.2. Push đã bị chặn trong clone này. Xem lý do ở `06-nhat-ky-quyet-dinh.md` mục 1.4.

1.5.3. Khi cần push, người dùng tự chạy lệnh push thẳng tới URL.

1.5.3.1. Lệnh này bỏ qua push URL đã chặn nhưng vẫn bị hook chặn.

1.5.3.2. Vì vậy cần thêm `--no-verify` để bỏ qua hook.

```bash
# Manual push by the owner after review
git push --no-verify https://github.com/ntphat691/notiz.git main
```

1.5.4. Repo GitHub phải được tạo trước khi push.

1.5.4.1. Tại thời điểm 2026-11-23, URL trên chưa truy cập được.

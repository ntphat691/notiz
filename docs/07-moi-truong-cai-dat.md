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

1.2.1. Cài thư viện và build extension.

```bash
# Install dependencies
npm install

# Build once into dist/
npm run build

# Rebuild automatically on file changes (readable output, inline source maps)
npm run dev
```

1.2.2. Các lệnh kiểm tra.

```bash
# Type-check the extension and the Vite config
npm run typecheck

# Unit tests of the native host (Python standard library unittest)
npm run test:host
```

1.2.3. Các lệnh sinh tài nguyên. Chỉ chạy khi cần.

1.2.3.1. `npm run generate:icons` sinh lại icon PNG trong `public/icons/`.

1.2.3.2. `npm run generate:key` in ra ID của extension.

1.2.3.3. `node scripts/generate-extension-key.mjs --new` tạo khóa mới. Lệnh này đổi ID extension nên phải cài lại host.

## 1.3. Cài extension vào trình duyệt

1.3.1. Build dự án để tạo thư mục `dist/`.

1.3.2. Mở trang quản lý extension.

1.3.2.1. Chrome: `chrome://extensions`.

1.3.2.2. Edge: `edge://extensions`.

1.3.3. Bật "Developer mode".

1.3.4. Bấm "Load unpacked" rồi chọn thư mục `dist/`.

1.3.5. ID của extension phải là `aoeclfakblgplbcfmalhdohakoicfonn`.

1.3.5.1. ID cố định nhờ khóa `key` trong `public/manifest.json`.

1.3.6. Sau mỗi lần build lại, bấm nút reload của extension trên trang quản lý.

## 1.4. Cài native host

1.4.1. Native host cần cài một lần trên mỗi máy.

```bash
# Preview what will be written, change nothing
bash scripts/install-native-host.sh --dry-run

# Register the Python host for Chrome and Edge (current user only)
bash scripts/install-native-host.sh

# Use another workspace folder
bash scripts/install-native-host.sh --workspace "E:\notes\notiz-workspace"

# Remove the registration (the workspace folder is kept)
bash scripts/uninstall-native-host.sh
```

1.4.2. Script ghi registry cho user hiện tại. Không cần quyền Administrator.

1.4.3. Script sinh ba file trong `native-host/`. Các file này không đưa vào git.

1.4.3.1. `host-config.json`: đường dẫn workspace.

1.4.3.2. `notiz_host.cmd`: gọi Python chạy `notiz_host.py`.

1.4.3.3. `com.ntphat691.notiz.json`: manifest của host, chứa ID extension được phép gọi.

1.4.4. Script dùng bản Python gốc của máy, kể cả khi đang ở trong một venv.

1.4.4.1. Lý do là host chỉ cần thư viện chuẩn. Venv của dự án khác có thể bị xóa và làm hỏng host.

1.4.4.2. Muốn chỉ định Python khác thì thêm tùy chọn `--python "<đường dẫn python.exe>"`.

1.4.5. Workspace mặc định là `D:\notiz-workspace`.

1.4.5.1. Host tự tạo thư mục này ở lần chạy đầu tiên.

1.4.5.2. Chạy lại script với `--workspace` để đổi thư mục.

1.4.6. Nếu di chuyển thư mục repo, phải chạy lại script cài đặt.

1.4.6.1. Lý do là registry và manifest của host chứa đường dẫn tuyệt đối.

1.4.7. Sau khi cài host, bấm reload extension rồi mở side panel.

1.4.7.1. Side panel hiện "Connected" kèm đường dẫn workspace là cài đặt thành công.

1.4.7.2. Nút "Test write and read" ghi rồi đọc lại file `.notiz/connection-test.txt` trong workspace.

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

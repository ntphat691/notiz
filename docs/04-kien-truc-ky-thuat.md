# 1. Kiến trúc kỹ thuật

## 1.1. Các thành phần của một extension MV3

1.1.1. `manifest.json` khai báo tên, phiên bản, permission và các điểm vào.

1.1.2. Service worker chạy nền, xử lý sự kiện.

1.1.2.1. Service worker không có DOM và không mở được hộp thoại chọn file.

1.1.3. Popup là cửa sổ nhỏ khi bấm icon extension. Dự án không dùng popup.

1.1.4. Side panel là bảng bên cạnh trang web, mở được lâu dài. Đây là giao diện chính.

1.1.5. Options page là trang cài đặt của extension.

1.1.6. Content script chạy bên trong trang web để đọc hoặc sửa nội dung trang.

1.1.7. Offscreen document là trang ẩn để dùng API cần DOM từ service worker.

## 1.2. Các phương án đọc ghi file local

1.2.1. Phương án A: File System Access API.

1.2.1.1. Người dùng chọn thư mục qua hộp thoại. Quyền có thể bị thu hồi khi mở lại trình duyệt.

1.2.1.2. Không chọn vì người dùng muốn truy cập workspace hoàn toàn tự động.

1.2.2. Phương án B: Native Messaging. Đây là phương án được chọn.

1.2.2.1. Chi tiết ở mục 1.3.

1.2.3. Phương án C: `chrome.downloads`, URL `file://`, OPFS, `chrome.storage`.

1.2.3.1. Không chọn vì không đọc ghi đầy đủ được file thật của người dùng.

## 1.3. Native Messaging

### 1.3.1. Luồng tổng quát

1.3.1.1. Side panel gửi yêu cầu tới service worker.

1.3.1.2. Service worker mở kết nối tới native host bằng `chrome.runtime.connectNative`.

1.3.1.3. Native host là script Python, đọc ghi file trong workspace rồi trả kết quả.

1.3.1.4. Khi có kết nối native đang mở, Chrome giữ service worker không bị dừng.

```text
side panel ──message──> service worker ──connectNative──> host (Python) ──> workspace/
```

### 1.3.2. Vai trò của native host

1.3.2.1. Host chỉ làm lớp truy cập file mỏng. Logic nghiệp vụ nằm ở phía TypeScript.

1.3.2.1.1. Lý do là code chạy ngoài sandbox càng ít càng an toàn và dễ review.

1.3.2.2. Host chỉ dùng thư viện chuẩn của Python. Không cần `pip install`.

1.3.2.3. Các thao tác dự kiến: đọc, ghi, liệt kê, tạo thư mục, di chuyển, xóa, tìm kiếm văn bản.

1.3.2.4. Ghi file theo kiểu atomic để tránh hỏng file khi đang ghi.

1.3.2.4.1. Cách làm là ghi ra file tạm rồi đổi tên đè lên file đích.

1.3.2.5. Xóa file thì chuyển vào thư mục `.notiz/trash/` thay vì xóa hẳn.

### 1.3.3. Giao thức tin nhắn

1.3.3.1. Mỗi tin nhắn là JSON, đứng trước là 4 byte độ dài.

1.3.3.2. Tin nhắn từ host gửi về extension tối đa 1 MB.

1.3.3.3. Tin nhắn từ extension gửi tới host tối đa 64 MB.

1.3.3.4. File lớn hơn giới hạn phải đọc theo từng phần.

1.3.3.4.1. Điều này chủ yếu ảnh hưởng tới file ảnh.

1.3.3.5. Dữ liệu nhị phân như ảnh được mã hóa base64 trong JSON.

### 1.3.4. Bảo mật của host

1.3.4.1. Mọi đường dẫn từ extension là đường dẫn tương đối so với gốc workspace.

1.3.4.2. Host chuẩn hóa đường dẫn và từ chối mọi đường dẫn thoát ra ngoài workspace.

1.3.4.2.1. Ví dụ bị từ chối: `../`, đường dẫn tuyệt đối, symlink trỏ ra ngoài.

1.3.4.3. Host không chạy lệnh hệ thống tùy ý.

1.3.4.4. Chỉ extension có ID nằm trong `allowed_origins` mới gọi được host.

1.3.4.5. Nếu file cấu hình hỏng, host không thoát mà trả lỗi `config_error` cho mọi yêu cầu.

1.3.4.5.1. Nhờ vậy side panel hiện được lý do lỗi thay vì chỉ báo mất kết nối.

### 1.3.5. Đăng ký host với trình duyệt

1.3.5.1. Host cần một file manifest JSON khai báo tên, đường dẫn chạy và `allowed_origins`.

1.3.5.2. Đường dẫn manifest được ghi vào registry Windows của user hiện tại.

1.3.5.2.1. Chrome dùng khóa `HKCU\Software\Google\Chrome\NativeMessagingHosts\<host-name>`.

1.3.5.2.2. Edge dùng khóa `HKCU\Software\Microsoft\Edge\NativeMessagingHosts\<host-name>`.

1.3.5.3. Trên Windows, trình duyệt chỉ chạy được file `.exe`, `.bat` hoặc `.cmd`.

1.3.5.3.1. Vì vậy cần một file `.cmd` hai dòng để gọi Python chạy host.

1.3.5.3.2. File `.cmd` nằm trong danh sách ngôn ngữ cho phép.

1.3.5.4. Extension cài unpacked cần ID cố định để ghi vào `allowed_origins`.

1.3.5.4.1. Cách làm là thêm khóa `key` vào `manifest.json` của extension.

1.3.5.4.2. Script sinh cặp khóa và tính ID sẽ viết bằng TypeScript hoặc Python.

1.3.5.4.3. File khóa riêng không đưa vào git.

### 1.3.6. Cài đặt host

1.3.6.1. Có một script cài đặt chạy một lần, gọi từ Git Bash.

1.3.6.2. Script ghi file manifest của host và ghi registry cho cả Chrome và Edge.

1.3.6.3. Script ghi registry bằng module `winreg` của Python.

1.3.6.4. Có script gỡ cài đặt tương ứng.

## 1.4. Mô hình dữ liệu trong workspace

### 1.4.1. Thư mục gốc

1.4.1.1. Đường dẫn mặc định là `D:\notiz-workspace`.

1.4.1.2. Đường dẫn lưu trong file cấu hình của host. Người dùng đổi được.

1.4.1.3. Thư mục `.notiz/` chứa dữ liệu nội bộ như index, trash.

### 1.4.2. Chủ đề

1.4.2.1. Mỗi chủ đề là một thư mục chứa file `topic.yaml`.

1.4.2.2. Chủ đề có thể lồng nhau bằng thư mục con.

1.4.2.3. Thư mục con tên `notes` và `assets` là tên dành riêng. Không dùng làm tên chủ đề.

1.4.2.4. Tên thư mục là slug viết thường, không dấu. Tên hiển thị lưu ở trường `title`.

### 1.4.3. Bookmark

1.4.3.1. Bookmark lưu trong `topic.yaml` của chủ đề chứa nó.

### 1.4.4. Ghi chú

1.4.4.1. Mỗi ghi chú là một file `.md` trong thư mục `notes/` của chủ đề.

1.4.4.2. Đầu file có front matter YAML chứa URL và tiêu đề trang nguồn.

### 1.4.5. Ảnh

1.4.5.1. Ảnh lưu trong thư mục `assets/` của chủ đề.

1.4.5.2. Ghi chú tham chiếu ảnh bằng đường dẫn tương đối, ví dụ `../assets/abc.png`.

1.4.5.2.1. Nhờ vậy ghi chú mở bằng trình soạn markdown khác vẫn thấy ảnh.

### 1.4.6. Index

1.4.6.1. Index lưu ở `.notiz/index.json`.

1.4.6.2. Index chứa cây chủ đề, danh sách ghi chú, bảng tra URL sang chủ đề.

1.4.6.3. File gốc là nguồn dữ liệu chính. Index chỉ là bản sao để tìm nhanh.

1.4.6.3.1. Nếu index hỏng hoặc lệch, extension dựng lại từ file gốc.

1.4.6.4. Index dùng JSON vì đọc ghi nhanh và không cần người dùng sửa tay.

### 1.4.7. Tìm kiếm

1.4.7.1. Tìm trong tất cả các trường có thể.

1.4.7.1.1. Chủ đề: tên, đường dẫn, mô tả, tag.

1.4.7.1.2. Bookmark: tiêu đề, URL, ghi chú kèm theo.

1.4.7.1.3. Ghi chú: tiêu đề, URL và tiêu đề trang nguồn, tag, nội dung.

1.4.7.2. Các trường ngắn tìm qua index để có kết quả nhanh.

1.4.7.3. Nội dung ghi chú tìm bằng native host quét file.

1.4.7.4. Tìm kiếm không phân biệt hoa thường và không phân biệt dấu tiếng Việt.

### 1.4.8. Ví dụ

```text
notiz-workspace/                      # default location: D:\notiz-workspace
otiz-workspace
├── workspace.yaml                    # workspace metadata, format version
├── .notiz/
│   ├── index.json                    # derived index, rebuildable
│   └── trash/                        # deleted files
└── topics/
    └── lap-trinh/                    # parent topic
        ├── topic.yaml
        └── chrome-extension/         # nested topic
            ├── topic.yaml            # title, tags, bookmarks
            ├── notes/
            │   └── 2026-11-23-sidepanel-api.md
            └── assets/
                └── 2026-11-23-sidepanel-shot.png
```

```yaml
# topic.yaml (draft)
title: Chrome extension
created_at: 2026-11-23T10:00:00+07:00
tags: [chrome, extension]
bookmarks:
  - url: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
    title: chrome.sidePanel API
    added_at: 2026-11-23T10:05:00+07:00
    note: Side panel lifecycle
```

```markdown
---
title: Side panel lifecycle
source_url: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
source_title: chrome.sidePanel API
created_at: 2026-11-23T10:10:00+07:00
tags: []
---

Side panel stays open across tab switches.

![Side panel](../assets/2026-11-23-sidepanel-shot.png)
```

## 1.5. Lưu ảnh

1.5.1. Chỉ hỗ trợ hai nguồn ảnh: dán từ clipboard và chụp vùng tự chọn.

1.5.1.1. Không lưu ảnh có sẵn trên trang. Nhờ vậy không cần quyền `<all_urls>`.

1.5.2. Dán từ clipboard.

1.5.2.1. Người dùng dán ảnh vào ô soạn ghi chú trong side panel.

1.5.2.2. Extension lưu ảnh vào `assets/` rồi chèn tham chiếu vào ghi chú.

1.5.3. Chụp vùng tự chọn.

1.5.3.1. Extension chèn một lớp phủ vào trang để người dùng kéo chọn vùng.

1.5.3.2. Extension chụp phần trang đang hiển thị bằng `chrome.tabs.captureVisibleTab`, rồi cắt theo vùng chọn.

1.5.3.3. Chỉ chụp được phần đang hiển thị trên màn hình. Không chụp phần phải cuộn mới thấy.

1.5.3.4. Thao tác chụp phải bắt đầu từ menu chuột phải hoặc phím tắt.

1.5.3.4.1. Lý do là quyền `activeTab` chỉ được cấp qua các thao tác này.

1.5.3.4.2. Nút bấm trong side panel không cấp `activeTab`. Muốn chụp từ side panel thì cần quyền `<all_urls>`.

1.5.3.5. Không chụp được trang hệ thống như `chrome://` hoặc Chrome Web Store.

## 1.6. Nhập bookmark từ trình duyệt

1.6.1. Workspace là nơi lưu trữ chính. Không ghi ngược vào bookmark trình duyệt.

1.6.2. Extension đọc cây bookmark bằng `chrome.bookmarks.getTree`.

1.6.3. Thư mục bookmark trình duyệt được chuyển thành chủ đề cùng tên.

1.6.3.1. Thư mục lồng nhau chuyển thành chủ đề lồng nhau.

1.6.4. Người dùng xem trước danh sách và chọn bookmark cần nhập.

1.6.5. Bookmark trùng URL với bookmark đã có trong workspace được đánh dấu trong danh sách xem trước.

1.6.5.1. Người dùng chọn cho từng mục: bỏ qua, gộp thông tin, hoặc vẫn thêm.

1.6.6. Extension ghi bookmark vào chủ đề tương ứng trong workspace.

1.6.7. Xóa khỏi trình duyệt là một bước riêng, cần người dùng bấm xác nhận.

1.6.7.1. Chỉ bookmark đã ghi thành công mới được xóa.

1.6.7.2. Trước khi xóa, extension lưu bản sao cây bookmark gốc vào `.notiz/` để khôi phục khi cần.

## 1.7. Menu chuột phải và phím tắt

### 1.7.1. Menu chuột phải

1.7.1.1. Tất cả mục nằm trong một nhóm cha duy nhất tên `notiz`.

1.7.1.2. Chrome và Edge tự hiện icon của extension cạnh nhóm cha.

1.7.1.2.1. Các mục con không gắn được icon ảnh riêng. Có thể thêm ký tự emoji vào tên mục nếu muốn.

1.7.1.3. Cấu trúc menu dự kiến như sau.

```text
notiz (extension icon)
├── Save page to topic        ▸ recent topics..., Choose another topic...
├── Capture area to topic     ▸ recent topics..., Choose another topic...
└── New note for this page
```

1.7.1.4. Tên chủ đề hiện trực tiếp trong menu con.

1.7.1.4.1. Chỉ hiện các chủ đề dùng gần đây, tối đa khoảng 10 mục.

1.7.1.4.2. Chủ đề lồng nhau hiện dạng đường dẫn, ví dụ `Lập trình / Chrome extension`.

1.7.1.4.3. Mục "Choose another topic..." mở side panel để chọn hoặc tạo chủ đề.

1.7.1.5. Menu phải được tạo sẵn trước khi người dùng bấm chuột phải.

1.7.1.5.1. Chrome không cho sửa menu ngay lúc đang mở. Vì vậy extension cập nhật danh sách mỗi khi chủ đề thay đổi.

1.7.1.6. Tên mục menu sẽ dịch theo ngôn ngữ hiển thị khi chốt ngôn ngữ.

### 1.7.2. Phím tắt

1.7.2.1. Mở hoặc đóng side panel.

1.7.2.2. Lưu nhanh trang hiện tại vào chủ đề dùng gần nhất.

1.7.2.3. Chụp vùng vào chủ đề dùng gần nhất.

1.7.2.4. Chrome cho phép extension đặt sẵn tối đa 4 phím tắt.

1.7.2.5. Người dùng đổi phím tắt ở trang `chrome://extensions/shortcuts` hoặc `edge://extensions/shortcuts`.

## 1.8. Permission dự kiến

1.8.1. `nativeMessaging`: giao tiếp với native host.

1.8.2. `sidePanel`: hiển thị giao diện chính.

1.8.3. `tabs`: đọc URL và tiêu đề tab đang xem để gợi ý chủ đề.

1.8.4. `contextMenus`: menu chuột phải.

1.8.5. `bookmarks`: đọc và xóa bookmark trình duyệt khi nhập.

1.8.6. `storage`: lưu cài đặt nhỏ và danh sách chủ đề dùng gần đây.

1.8.7. `activeTab`: chụp ảnh tab đang xem khi người dùng thao tác.

1.8.8. `scripting`: chèn lớp phủ chọn vùng vào trang khi chụp.

1.8.9. Phím tắt khai báo trong khóa `commands`, không cần permission riêng.

1.8.10. Không xin quyền `<all_urls>`.

1.8.11. Mỗi permission chỉ thêm vào `manifest.json` khi chức năng dùng nó được hiện thực.

1.8.11.1. Hiện tại manifest chỉ có `nativeMessaging` và `sidePanel`.

## 1.9. Cấu trúc thư mục mã nguồn

```text
notiz/
├── CLAUDE.md
├── README.md
├── docs/                     # Vietnamese project documents
├── public/                   # copied as-is into dist/
│   ├── manifest.json         # includes "key" for a fixed extension ID
│   ├── _locales/{en,vi}/     # UI strings
│   └── icons/                # generated by scripts/generate_icons.py
├── src/
│   ├── background/           # service worker, native host connection
│   ├── sidepanel/            # main UI
│   └── shared/               # host protocol, i18n, shared helpers
├── native-host/
│   ├── notiz_host.py         # native messaging host (stdlib only)
│   ├── install.py            # write host files and registry keys
│   ├── uninstall.py
│   └── tests/                # unittest
├── scripts/                  # build helpers and install wrappers
└── dist/                     # build output, used for "Load unpacked"
```

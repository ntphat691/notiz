# 1. Kiến trúc kỹ thuật

## 1.1. Các thành phần của một extension MV3

1.1.1. `manifest.json` khai báo tên, phiên bản, permission và các điểm vào.

1.1.2. Service worker chạy nền, xử lý sự kiện.

1.1.2.1. Service worker không có DOM và không mở được hộp thoại chọn file.

1.1.3. Popup là cửa sổ nhỏ khi bấm icon extension.

1.1.3.1. Popup tự đóng khi mất focus. Điều này gây khó khăn khi mở hộp thoại chọn file.

1.1.4. Side panel là bảng bên cạnh trang web, mở được lâu dài.

1.1.5. Extension page là trang HTML riêng mở trong tab, ví dụ `chrome-extension://<id>/app.html`.

1.1.6. Options page là trang cài đặt của extension.

1.1.7. Content script chạy bên trong trang web để đọc hoặc sửa nội dung trang.

1.1.8. Offscreen document là trang ẩn để dùng API cần DOM từ service worker.

## 1.2. Các phương án đọc ghi file local

### 1.2.1. Phương án A: File System Access API

1.2.1.1. Dùng `showOpenFilePicker`, `showSaveFilePicker`, `showDirectoryPicker`.

1.2.1.2. Người dùng phải chọn file hoặc thư mục qua hộp thoại ít nhất một lần.

1.2.1.2.1. Lần chọn đầu tiên luôn cần thao tác của người dùng. Không tự động hóa được.

1.2.1.2.2. Extension không thể tự chỉ định một đường dẫn tuyệt đối như `D:\notiz-workspace`.

1.2.1.3. Có thể đọc và ghi trực tiếp vào file đã chọn.

1.2.1.4. Handle của file hoặc thư mục lưu được vào IndexedDB để dùng lại.

1.2.1.5. Sau khi khởi động lại trình duyệt, quyền có thể bị thu hồi.

1.2.1.5.1. Xin lại quyền bằng `requestPermission` cần một cú click của người dùng.

1.2.1.5.2. Chrome có cơ chế giữ quyền lâu dài. Mức áp dụng cho extension cần kiểm chứng thực tế.

1.2.1.6. Chỉ gọi được từ trang có giao diện như side panel hoặc extension page.

1.2.1.7. Không có phần cài đặt ngoài extension.

1.2.1.8. Chrome và Edge đều hỗ trợ vì cùng nền Chromium.

1.2.1.9. Không truy cập được thư mục hệ thống nhạy cảm như `C:\Windows`.

### 1.2.2. Phương án B: Native Messaging

1.2.2.1. Extension giao tiếp với một chương trình chạy trên máy, gọi là native host.

1.2.2.2. Native host có thể viết bằng Python.

1.2.2.3. Native host có toàn quyền đọc ghi file theo quyền của user Windows.

1.2.2.4. Không cần hộp thoại chọn file. Không cần xin lại quyền.

1.2.2.5. Cần cài thêm native host và đăng ký vào registry Windows.

1.2.2.5.1. Chrome dùng khóa `HKCU\Software\Google\Chrome\NativeMessagingHosts`.

1.2.2.5.2. Edge dùng khóa `HKCU\Software\Microsoft\Edge\NativeMessagingHosts`.

1.2.2.5.3. Việc đăng ký có thể tự động bằng một script cài đặt chạy một lần.

1.2.2.6. File manifest của host phải ghi ID extension trong `allowed_origins`.

1.2.2.6.1. Extension cài unpacked cần khóa `key` trong manifest để ID cố định.

1.2.2.7. Máy phải có Python, hoặc phải đóng gói host thành file chạy.

1.2.2.8. Rủi ro bảo mật cao hơn nên host chỉ được truy cập trong workspace.

### 1.2.3. Phương án C: Các cách hạn chế

1.2.3.1. `chrome.downloads` chỉ ghi được file vào thư mục Downloads. Không đọc được.

1.2.3.2. Đọc qua URL `file://` cần người dùng bật "Allow access to file URLs". Chỉ đọc, không ghi.

1.2.3.3. Thẻ `<input type="file">` chỉ đọc được file người dùng chọn mỗi lần.

1.2.3.4. OPFS lưu file trong vùng riêng của trình duyệt. Người dùng không thấy file trong Explorer.

1.2.3.5. `chrome.storage` và IndexedDB lưu dữ liệu nội bộ, không phải file thật.

## 1.3. Phương án được chọn cho workspace

1.3.1. Giai đoạn đầu dùng phương án A.

1.3.1.1. Lý do là chỉ cần Load unpacked, không cài thêm gì.

1.3.2. Luồng thiết lập workspace dự kiến như sau.

1.3.2.1. Lần đầu mở side panel, extension hiện nút "Chọn workspace".

1.3.2.2. Người dùng chọn hoặc tạo một thư mục, ví dụ `Documents\notiz-workspace`.

1.3.2.3. Extension lưu handle thư mục vào IndexedDB.

1.3.2.4. Các lần sau, extension tự kiểm tra quyền bằng `queryPermission`.

1.3.2.5. Nếu quyền còn thì dùng ngay, không hỏi gì.

1.3.2.6. Nếu quyền mất thì hiện nút "Mở lại workspace". Chỉ cần một cú click.

1.3.3. Việc cấp quyền hoàn toàn tự động không làm được với phương án A.

1.3.3.1. Đây là giới hạn bảo mật của trình duyệt.

1.3.3.2. Nếu cần hoàn toàn tự động thì bổ sung phương án B sau.

1.3.4. Mã nguồn tách lớp lưu trữ thành một interface chung.

1.3.4.1. Mục đích là đổi từ A sang B mà không sửa phần giao diện.

## 1.4. API dự kiến cho chức năng chính

1.4.1. `chrome.sidePanel`: hiển thị giao diện chính.

1.4.2. `chrome.tabs`: lấy URL và tiêu đề của tab đang xem.

1.4.3. `chrome.contextMenus`: menu chuột phải để lưu đoạn văn bản hoặc trang vào chủ đề.

1.4.4. `chrome.commands`: phím tắt mở side panel hoặc lưu nhanh.

1.4.5. `chrome.bookmarks`: chỉ dùng nếu chọn đồng bộ với bookmark của trình duyệt.

1.4.6. Thư viện `yaml` trên npm: đọc ghi file YAML.

## 1.5. Cấu trúc workspace đề xuất

1.5.1. Cấu trúc dưới đây là đề xuất, chưa chốt.

1.5.2. Mỗi chủ đề là một thư mục con.

1.5.3. Thông tin chủ đề và bookmark lưu trong `topic.yaml`.

1.5.4. Ghi chú lưu thành file text riêng trong thư mục `notes/`.

```text
notiz-workspace/
├── workspace.yaml              # workspace metadata, format version
└── topics/
    └── chrome-extension-mv3/   # one folder per topic (slug)
        ├── topic.yaml          # title, tags, created_at, bookmarks
        └── notes/
            └── 2026-11-23-sidepanel-api.md
```

```yaml
# topic.yaml (draft)
title: Chrome extension MV3
created_at: 2026-11-23T10:00:00+07:00
tags: [chrome, extension]
bookmarks:
  - url: https://developer.chrome.com/docs/extensions/reference/api/sidePanel
    title: chrome.sidePanel API
    added_at: 2026-11-23T10:05:00+07:00
    note: Side panel lifecycle
```

## 1.6. Cấu trúc thư mục mã nguồn dự kiến

1.6.1. Cấu trúc dưới đây là dự kiến, sẽ cập nhật khi bắt đầu code.

```text
notiz/
├── CLAUDE.md
├── README.md
├── docs/                 # Vietnamese project documents
├── src/
│   ├── manifest.json
│   ├── background/       # service worker
│   ├── sidepanel/        # main UI
│   ├── options/          # settings page
│   └── shared/           # storage interface, models, utils
├── native-host/          # Python native messaging host (only if option B)
├── scripts/              # build / install shell scripts
└── dist/                 # build output, used for "Load unpacked"
```

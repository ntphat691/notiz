# 1. Quy tắc code

## 1.1. Ngôn ngữ được phép

1.1.1. Chỉ dùng TypeScript, JavaScript, Python, Shell, Bash, Windows batch (`.cmd`).

1.1.1.1. Mục đích là để người dùng có thể review toàn bộ code.

1.1.2. Code của extension ưu tiên TypeScript.

1.1.3. JavaScript chỉ dùng cho file cấu hình hoặc khi TypeScript không phù hợp.

1.1.4. Python dùng cho native messaging host và script cài đặt host.

1.1.4.1. Code Python của host chỉ dùng thư viện chuẩn.

1.1.5. Shell và Bash dùng cho script build, cài đặt, đóng gói.

1.1.5.1. Môi trường chính là Windows nên script cần chạy được trên Git Bash.

1.1.6. Dùng ngôn ngữ khác phải hỏi người dùng trước.

1.1.7. File `.cmd` dùng cho việc khởi chạy trên Windows, ví dụ gọi Python chạy native host.

1.1.7.1. File `.cmd` nên ngắn. Logic phức tạp đặt trong Python hoặc Bash.

## 1.2. Ngôn ngữ tự nhiên trong code

1.2.1. Tên biến, hàm, class, file viết bằng tiếng Anh.

1.2.2. Comment viết bằng tiếng Anh.

1.2.3. Docstring và JSDoc/TSDoc viết bằng tiếng Anh.

1.2.4. Thông báo log và lỗi viết bằng tiếng Anh.

1.2.5. Chuỗi hiển thị cho người dùng hỗ trợ tiếng Anh và tiếng Việt.

1.2.5.1. Tiếng Anh là ngôn ngữ mặc định.

1.2.5.2. Chuỗi hiển thị không viết cứng trong code. Mọi chuỗi lấy từ file ngôn ngữ.

1.2.5.3. Dùng `chrome.i18n` với thư mục `_locales/en` và `_locales/vi`.

1.2.5.4. `chrome.i18n` chọn ngôn ngữ theo ngôn ngữ của trình duyệt. Việc cho người dùng tự chọn trong cài đặt sẽ xem xét sau.

## 1.3. Phong cách code

1.3.1. Code phải dễ đọc để người dùng review.

1.3.2. Hàm ngắn, mỗi hàm làm một việc.

1.3.3. Comment giải thích lý do, không lặp lại điều code đã nói rõ.

1.3.4. Hàm public phải có docstring hoặc TSDoc.

1.3.5. TypeScript bật chế độ `strict`.

1.3.6. Hạn chế dùng `any`. Nếu bắt buộc thì ghi comment lý do.

1.3.7. Python theo PEP 8 và có type hint.

## 1.4. Ràng buộc riêng của Chrome extension

1.4.1. Tuân thủ Manifest V3.

1.4.2. Không dùng remote code.

1.4.2.1. MV3 cấm tải và chạy script từ server ngoài.

1.4.3. Không dùng `eval` hoặc `new Function`.

1.4.4. Service worker có thể bị dừng bất kỳ lúc nào.

1.4.4.1. Không lưu trạng thái quan trọng trong biến toàn cục của service worker.

1.4.4.2. Trạng thái cần giữ phải lưu vào `chrome.storage` hoặc IndexedDB.

1.4.5. Chỉ xin permission thực sự cần.

1.4.5.1. Mỗi permission trong `manifest.json` phải có lý do ghi trong tài liệu.

1.4.6. Code chỉ dùng API có trên cả Chrome và Edge.

1.4.6.1. API chỉ có trên một trình duyệt phải có phương án dự phòng.

## 1.5. Công cụ

1.5.1. Build dùng Vite, xuất ra thư mục `dist/` để Load unpacked.

1.5.1.1. Vite là công cụ build, không phải UI framework.

1.5.2. Giao diện viết bằng TypeScript thuần và DOM API. Không dùng React, Vue hay framework khác.

1.5.3. Trình quản lý gói là `npm`.

1.5.4. Kiểm tra code: ESLint và Prettier.

1.5.5. Unit test: Vitest cho TypeScript, pytest cho Python.

1.5.6. Kiểu dữ liệu cho Chrome API: gói `@types/chrome`.

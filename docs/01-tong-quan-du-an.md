# 1. Tổng quan dự án notiz

## 1.1. Mô tả chung

1.1.1. Dự án là một Chrome extension.

1.1.2. Tên tạm thời của dự án là `notiz`. Tên chính thức chưa chốt.

1.1.3. Extension hỗ trợ người dùng thu thập thông tin theo chủ đề khi duyệt web.

1.1.3.1. Phạm vi rộng hơn một ứng dụng ghi chú thông thường.

## 1.2. Chức năng định hướng

1.2.1. Ghi chú theo chủ đề.

1.2.1.1. Khi đang duyệt web, người dùng ghi chú vào một chủ đề.

1.2.1.2. Nếu chủ đề chưa có thì tạo mới ngay tại chỗ.

1.2.2. Quản lý bookmark theo chủ đề.

1.2.2.1. Người dùng lưu trang đang xem vào một chủ đề.

1.2.2.2. Nếu chủ đề chưa có thì tạo mới ngay tại chỗ.

1.2.3. Chủ đề có thể lồng nhau. Có index để tìm kiếm nhanh.

1.2.4. Ghi chú dạng markdown, kèm URL và tiêu đề trang nguồn.

1.2.4.1. Ghi chú có thể chứa ảnh.

1.2.5. Nhập bookmark từ trình duyệt vào workspace.

1.2.5.1. Sau khi nhập, bookmark được xóa khỏi trình duyệt.

1.2.5.2. Workspace là nơi lưu trữ chính. Extension không ghi vào thanh bookmark trình duyệt.

1.2.6. Dữ liệu lưu thành file markdown và YAML trong một thư mục riêng, gọi là workspace.

1.2.7. Giao diện chính là side panel. Có thêm menu chuột phải và phím tắt.

1.2.7.1. Giao diện mặc định tiếng Anh, có hỗ trợ tiếng Việt.

1.2.8. Chi tiết từng chức năng sẽ bổ sung sau.

## 1.3. Môi trường chạy

1.3.1. Trình duyệt mục tiêu là Chrome bản mới nhất.

1.3.2. Trình duyệt mục tiêu thứ hai là Microsoft Edge bản mới nhất.

1.3.3. Extension dùng Manifest V3.

1.3.3.1. Manifest V2 đã bị Chrome ngừng hỗ trợ nên không dùng.

1.3.4. Hệ điều hành chính của người dùng là Windows 11.

1.3.4.1. Việc hỗ trợ macOS hoặc Linux chưa chốt.

## 1.4. Cách cài đặt

1.4.1. Extension được cài từ source local.

1.4.2. Cách cài là bật Developer mode rồi chọn "Load unpacked".

1.4.2.1. Chrome dùng trang `chrome://extensions`.

1.4.2.2. Edge dùng trang `edge://extensions`.

1.4.3. Chưa có kế hoạch phát hành lên Chrome Web Store hoặc Edge Add-ons.

1.4.4. Hướng dẫn chi tiết nằm ở `07-moi-truong-cai-dat.md`.

## 1.5. Yêu cầu cốt lõi đã biết

1.5.1. Extension phải đọc và ghi được file trong workspace trên máy local.

1.5.2. Phương án kỹ thuật nằm ở `04-kien-truc-ky-thuat.md`.

## 1.6. Phạm vi chưa xác định

1.6.1. Cấu trúc dữ liệu của chủ đề, ghi chú, bookmark chưa chốt.

1.6.2. Các câu hỏi cụ thể được liệt kê ở `05-cau-hoi-mo.md`.

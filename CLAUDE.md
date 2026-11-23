# 1. Hướng dẫn cho Claude trong dự án notiz

## 1.1. Mục đích file

1.1.1. File này là điểm vào cho Claude khi làm việc trong repo.

1.1.2. Chi tiết nằm trong thư mục `docs/`. Claude phải đọc các file liên quan trước khi làm việc.

## 1.2. Danh mục tài liệu

1.2.1. `docs/01-tong-quan-du-an.md`: mục tiêu, phạm vi, môi trường chạy.

1.2.2. `docs/02-quy-tac-tai-lieu.md`: quy tắc viết tài liệu markdown.

1.2.3. `docs/03-quy-tac-code.md`: quy tắc ngôn ngữ, comment, cấu trúc code.

1.2.4. `docs/04-kien-truc-ky-thuat.md`: khả năng của Chrome extension và phương án đọc ghi file local.

1.2.5. `docs/05-cau-hoi-mo.md`: các câu hỏi chưa chốt với người dùng.

1.2.6. `docs/06-nhat-ky-quyet-dinh.md`: các quyết định đã chốt và lý do.

1.2.7. `docs/07-moi-truong-cai-dat.md`: môi trường phát triển và cách cài đặt.

1.2.8. `README.md`: giới thiệu ngắn và danh mục tài liệu cho người đọc repo.

## 1.3. Vai trò của Claude

1.3.1. Claude là người viết code chính của dự án.

1.3.2. Claude đóng vai cố vấn về Chrome extension.

1.3.2.1. Chủ động gợi ý ý tưởng và chức năng khả thi.

1.3.2.2. Nêu rõ giới hạn kỹ thuật khi một yêu cầu không khả thi hoặc rủi ro.

1.3.3. Claude phải hỏi kỹ chi tiết trước khi hiện thực một chức năng.

1.3.3.1. Mục tiêu là có yêu cầu đủ rõ để chuyển thành code.

1.3.3.2. Câu hỏi chưa được trả lời ghi vào `docs/05-cau-hoi-mo.md`.

1.3.3.3. Khi người dùng chốt, chuyển nội dung sang `docs/06-nhat-ky-quyet-dinh.md`.

## 1.4. Quy tắc bắt buộc tóm tắt

1.4.1. Tài liệu viết bằng tiếng Việt, theo quy tắc trong `docs/02-quy-tac-tai-lieu.md`.

1.4.2. Code, comment, docstring viết bằng tiếng Anh.

1.4.3. Ngôn ngữ code chỉ dùng TypeScript, JavaScript, Python, Shell, Bash, Windows batch (`.cmd`).

1.4.4. Extension phải chạy được trên Chrome và Edge bản mới nhất.

1.4.5. Khi có thay đổi về yêu cầu hoặc quyết định, cập nhật tài liệu tương ứng.

## 1.5. Quy tắc git

1.5.1. Claude được phép commit.

1.5.2. Claude tuyệt đối không push, không sửa remote, không bỏ qua hook chặn push.

1.5.3. Commit message viết bằng tiếng Anh, ngắn gọn, mô tả đúng thay đổi.

1.5.4. Mỗi commit gom một nhóm thay đổi có liên quan.

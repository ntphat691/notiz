# 1. Quy tắc viết tài liệu

## 1.1. Định dạng file

1.1.1. Tài liệu viết bằng markdown, đuôi `.md`.

1.1.2. Tài liệu chung đặt trong thư mục `docs/`.

1.1.3. Tên file dùng tiền tố số hai chữ số để giữ thứ tự.

1.1.3.1. Ví dụ: `01-tong-quan-du-an.md`.

1.1.4. Tên file viết thường, không dấu, nối bằng dấu gạch ngang.

1.1.5. Một file quá dài hoặc chứa nhiều chủ đề thì tách thành nhiều file.

## 1.2. Cấu trúc đánh số

1.2.1. Nội dung đánh số theo cấp từ cao xuống thấp.

1.2.1.1. Cấp 1 là `1.`, cấp 2 là `1.1.`, cấp 3 là `1.1.1.`, cấp 4 là `1.1.1.1.`.

1.2.2. Mỗi số kết thúc bằng dấu chấm.

1.2.3. Cấp 1 và cấp 2 dùng heading markdown.

1.2.3.1. Cấp 1 dùng `#`.

1.2.3.2. Cấp 2 dùng `##`.

1.2.4. Từ cấp 3 trở xuống viết dạng dòng văn bản có số ở đầu.

1.2.4.1. Ngoại lệ: cấp 3 được dùng `###` khi mục đó có nhiều mục con.

1.2.5. Giữa hai mục đánh số có một dòng trống.

1.2.5.1. Lý do là markdown sẽ gộp các dòng liền nhau thành một đoạn khi hiển thị.

1.2.6. Không nhảy cấp. Ví dụ không đi thẳng từ `1.1.` xuống `1.1.1.1.`.

## 1.3. Văn phong

1.3.1. Viết bằng tiếng Việt.

1.3.2. Câu văn ngắn gọn, xúc tích.

1.3.3. Câu không quá ngắn đến mức mất nghĩa.

1.3.4. Câu không quá dài đến mức khó đọc.

1.3.5. Phần bổ sung trong câu phải ngắn.

1.3.5.1. Nếu phần bổ sung dài thì tách thành câu riêng.

1.3.5.2. Có thể tách thành một mục cấp thấp hơn.

1.3.6. Thuật ngữ kỹ thuật giữ nguyên tiếng Anh khi không có từ tiếng Việt thông dụng.

1.3.6.1. Ví dụ: service worker, manifest, side panel.

1.3.7. Tên file, tên hàm, lệnh đặt trong cặp dấu backtick.

## 1.4. Khối code trong tài liệu

1.4.1. Khối code được phép xuất hiện xen giữa các mục.

1.4.2. Khối code phải ghi rõ ngôn ngữ, ví dụ `ts`, `json`, `bash`.

1.4.3. Comment trong khối code viết bằng tiếng Anh.

## 1.5. Cập nhật tài liệu

1.5.1. Khi yêu cầu thay đổi, cập nhật tài liệu cùng lúc với code.

1.5.2. Quyết định đã chốt ghi vào `06-nhat-ky-quyet-dinh.md` kèm ngày và lý do.

1.5.3. Mục lỗi thời phải xóa hoặc sửa. Không để nội dung mâu thuẫn.

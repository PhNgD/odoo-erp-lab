
# Vòng đời Lead/Cơ hội & Đóng Thắng/Mất



### 1. Khảo sát trường dữ liệu “Thuộc tính 1”

Đầu tiên, em tiến hành kiểm tra trường dữ liệu có tên “Thuộc tính 1” xuất hiện trong biểu mẫu Lead/Cơ hội của ứng dụng CRM.

Trong quá trình khảo sát, em mở một bản ghi Lead và tìm vị trí hiển thị của trường. Sau đó, em truy cập phần chỉnh sửa thuộc tính để kiểm tra thông tin cấu hình. Kết quả cho thấy trường “Thuộc tính 1” đang tồn tại trên giao diện và được cấu hình với kiểu dữ liệu Văn bản (Text). Trường không có giá trị mặc định và tùy chọn hiển thị trong thẻ chưa được bật.

Qua đó, em xác nhận được sự tồn tại cũng như một số đặc điểm cấu hình của trường dữ liệu này. Tuy nhiên, nguồn gốc kỹ thuật, module tạo trường và mục đích sử dụng ban đầu vẫn chưa được xác định. Vì vậy, cần tiếp tục kiểm tra để làm rõ đây là thuộc tính được tạo từ cấu hình Odoo hay được bổ sung bởi một thành phần tùy chỉnh khác.

### 2.. Kiểm tra bản ghi “50.000 đ”

Tiếp theo, em tiến hành kiểm tra bản ghi có tên “50.000 đ” xuất hiện trong hệ thống CRM nhằm xác định nguồn gốc và mục đích của dữ liệu này.

Qua quá trình đối chiếu, em xác nhận đây là bản ghi do chính em tạo trước đó để phục vụ việc khảo sát và tìm hiểu các chức năng của Odoo 19. Do đó, bản ghi này thuộc dữ liệu thử nghiệm trong quá trình sử dụng hệ thống, không phải dữ liệu phát sinh không rõ nguồn gốc.

Việc xác định bản ghi giúp phân biệt dữ liệu được tạo ra trong quá trình kiểm thử với dữ liệu nghiệp vụ thực tế, đồng thời tránh đưa ra nhận định sai về tình trạng dữ liệu của hệ thống.

### 3. Kiểm tra chức năng Đánh dấu là mất (Mark as Lost)

Đây là nội dung quan trọng trong quá trình khảo sát vì có liên quan trực tiếp đến việc kết thúc vòng đời của một cơ hội kinh doanh.

Em tiến hành mở một cơ hội trên giao diện CRM và sử dụng chức năng **Đánh dấu là mất (Mark as Lost)**. Khi thực hiện thao tác, hệ thống hiển thị một hộp thoại yêu cầu lựa chọn lý do mất. Các lý do được hiển thị bao gồm:

- Quá đắt.
- Không có đủ nhân lực hoặc kỹ năng.
- Không đủ tồn kho.

Sau khi kiểm tra các lựa chọn, em tiến hành thử nghiệm bằng cách không chọn bất kỳ lý do nào và nhấn xác nhận đánh dấu là mất. Kết quả thực tế cho thấy hệ thống vẫn cho phép thực hiện thao tác và chuyển bản ghi sang trạng thái Mất.

Qua kết quả này, em nhận thấy mặc dù hệ thống có cung cấp danh sách lý do mất nhưng việc lựa chọn lý do hiện chưa được bắt buộc trước khi đóng cơ hội. Điều này có thể ảnh hưởng đến tính đầy đủ của thông tin khi theo dõi và phân tích các cơ hội kinh doanh không thành công.

Vì vậy, đây là một điểm cần được lưu ý và đối chiếu với yêu cầu nghiệp vụ của Flow 1, đặc biệt là quy định về việc bắt buộc cung cấp lý do khi đóng một cơ hội ở trạng thái Mất.

### 4. Kiểm tra nút điều hướng trên giao diện Pipeline

Tiếp theo, em khảo sát giao diện Pipeline trong ứng dụng CRM. Đây là giao diện giúp người dùng theo dõi các cơ hội kinh doanh theo từng giai đoạn của quy trình bán hàng.

Qua quan sát, em ghi nhận hệ thống hiện đang hiển thị các giai đoạn gồm:

- Mới.
- Đủ điều kiện.
- Đề xuất.
- Đạt.

Sau đó, em tiến hành nhấn nút mũi tên `»` nằm ở phía bên phải khu vực hiển thị các giai đoạn. Kết quả cho thấy hệ thống xuất hiện mục **Thêm giai đoạn (Add Stage)**.

Thông qua thao tác này, em xác nhận được hành vi thực tế của nút điều hướng trên giao diện Pipeline. Đây là chức năng liên quan đến việc quản lý các giai đoạn bán hàng, cho phép người dùng truy cập thao tác bổ sung giai đoạn mới vào quy trình.

### 5. Kiểm tra Action menu trong chế độ List View

Nội dung tiếp theo là kiểm tra các chức năng trong menu Tác vụ (Action) khi sử dụng chế độ xem danh sách (List View).

Đầu tiên, em chuyển giao diện CRM từ dạng Kanban sang dạng List View. Sau đó, em chọn một bản ghi Lead/Cơ hội để hệ thống hiển thị thanh công cụ thao tác tương ứng. Khi nhấn vào menu **Tác vụ**, em ghi nhận các chức năng sau:

- **Xuất:** Cho phép xuất thông tin của các bản ghi được chọn.
- **Nhân bản:** Tạo bản ghi mới dựa trên thông tin của bản ghi hiện tại.
- **Lưu trữ:** Đưa bản ghi vào trạng thái lưu trữ.
- **Bỏ lưu trữ:** Khôi phục bản ghi đã được lưu trữ.
- **Xóa:** Xóa bản ghi được chọn.
- **Đánh dấu là mất:** Chuyển cơ hội sang trạng thái Mất.
- **Chuyển đổi thành cơ hội:** Chuyển Lead thành Opportunity để tiếp tục quy trình bán hàng.
- **Hợp nhất:** Kết hợp các bản ghi được chọn.
- **Gửi email:** Hỗ trợ gửi thư điện tử liên quan đến khách hàng.
- **Thêm/Xóa người theo dõi:** Quản lý danh sách người theo dõi bản ghi.
- **Gửi SMS:** Hỗ trợ gửi tin nhắn đến khách hàng.
- **Tăng cường:** Cung cấp chức năng hỗ trợ bổ sung trên hệ thống.

Qua quá trình kiểm tra, em xác nhận menu Tác vụ đang hiển thị các chức năng quản lý và xử lý Lead/Cơ hội như trên. Những chức năng này hỗ trợ người dùng thực hiện các thao tác trực tiếp trên danh sách mà không cần mở từng bản ghi riêng lẻ.

### 6. Kết quả khảo sát và đánh giá ban đầu

Sau khi thực hiện các nội dung được giao, em đã kiểm tra và ghi nhận được những kết quả chính trên hệ thống Odoo 19 như sau:

| Nội dung kiểm tra | Kết quả ghi nhận |
|---|---|
| Trường “Thuộc tính 1” | Tồn tại trên biểu mẫu CRM, kiểu dữ liệu Văn bản. |
| Bản ghi “50.000 đ” | Do em tạo trong quá trình khảo sát hệ thống. |
| Chức năng Đánh dấu là mất | Cho phép đóng cơ hội khi không chọn lý do mất. |
| Nút `»` trên Pipeline | Hiển thị mục Thêm giai đoạn. |
| Action menu trong List View | Hiển thị các chức năng quản lý và thao tác trên bản ghi. |

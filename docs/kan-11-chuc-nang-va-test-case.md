# KAN-11 — Danh sách chức năng và tình huống kiểm thử cơ bản

## 1. Mục đích và phạm vi

Tài liệu này tổng hợp các chức năng CRM cần xem xét triển khai và những tình huống cơ bản nên kiểm tra. Phạm vi gồm năm luồng nghiệp vụ và hai chức năng AI:

1. Tiếp nhận, phân công lead.
2. Đánh giá lead và tạo cơ hội.
3. Theo dõi pipeline.
4. Lập và hoàn thành hoạt động chăm sóc.
5. Bàn giao cơ hội cho báo giá và xử lý hồ sơ trùng.
6. AI chấm xác suất chuyển đổi lead.
7. AI phát hiện lead/khách hàng có khả năng trùng.

Đây là tài liệu phân tích và kế hoạch kiểm thử, không phải xác nhận các chức năng đã được triển khai thành công.

## 2. Vai trò sử dụng

| Vai trò | Công việc chính |
|---|---|
| Nhân viên kinh doanh | Xử lý lead và cơ hội được phân công; cập nhật nhu cầu, trao đổi và tiến độ bán hàng. |
| Quản lý kinh doanh | Phân công lead, theo dõi pipeline của nhóm và duyệt các trường hợp cần quyền quản lý. |
| Nhân viên chăm sóc khách hàng | Tạo lịch, ghi nhận hoạt động và kết quả chăm sóc trong phạm vi được cấp quyền. |

Quyền phải được kiểm tra ở phía máy chủ, không chỉ ẩn nút trên giao diện. Cần kiểm tra cả trường hợp người dùng mở trực tiếp đường dẫn hoặc gọi thao tác khi không có quyền.

## 3. Danh sách chức năng cần có

### 3.1. Tiếp nhận và phân công lead — CRM-FR-01

- Tạo lead từ thông tin khách hàng được tiếp nhận.
- Lưu nguồn tiếp nhận, thông tin liên hệ, nhu cầu và người/đội phụ trách.
- Kiểm tra trường bắt buộc trước khi lưu.
- Kiểm tra dấu hiệu trùng trước khi tạo hồ sơ mới.
- Phân công lead cho đúng người hoặc đội.
- Khi nhập dữ liệu hàng loạt có lỗi, chỉ rõ dòng cần sửa.
- Gửi thông báo cho người được giao lead nếu chức năng thông báo đã được cấu hình.

**Kết quả cần đạt:** Lead có nguồn và người chịu trách nhiệm; gửi lại cùng một yêu cầu/định danh nguồn không tạo thêm lead ngoài ý muốn.

### 3.2. Đánh giá lead và tạo cơ hội — CRM-FR-02

- Mở lead và xem lịch sử trao đổi.
- Cập nhật nhu cầu, mức độ phù hợp và thông tin còn thiếu.
- Kiểm tra khách hàng đã có hồ sơ trong hệ thống hay chưa.
- Chuyển lead sang trạng thái phù hợp theo quy tắc đã được chốt.
- Tạo opportunity có liên kết về lead/khách hàng nguồn khi lead đủ điều kiện.
- Ghi lại lý do khi chưa đủ điều kiện hoặc không tiếp tục xử lý.

**Kết quả cần đạt:** Lead và opportunity có liên kết nguồn rõ ràng; thao tác chuyển đổi lặp không tạo nhiều khách hàng hoặc cơ hội ngoài ý muốn. Điểm AI không tự quyết định việc chuyển trạng thái.

### 3.3. Quản lý pipeline và giai đoạn cơ hội — CRM-FR-03

- Hiển thị danh sách cơ hội theo giai đoạn.
- Lưu giá trị dự kiến và ngày dự kiến chốt nếu có.
- Cho phép người có quyền cập nhật giai đoạn.
- Kiểm tra điều kiện trước khi chuyển giai đoạn.
- Lưu người thay đổi, thời điểm và trạng thái trước/sau.
- Khi đánh dấu thắng/thua, lưu căn cứ hoặc lý do theo quy tắc được duyệt.
- Có quy trình mở lại cơ hội và giữ được lịch sử cũ.

**Kết quả cần đạt:** Pipeline phản ánh đúng giai đoạn hiện tại; hai người cùng sửa một cơ hội không làm mất lịch sử hoặc ghi đè âm thầm. Giá trị pipeline không tự được xem là doanh thu đã ghi sổ.

### 3.4. Lập và hoàn thành hoạt động chăm sóc — CRM-FR-04

- Tạo hoạt động gắn với khách hàng hoặc cơ hội.
- Chọn loại hoạt động, thời gian, múi giờ và người thực hiện.
- Ghi mục tiêu/nội dung cần trao đổi.
- Hiển thị hoạt động sắp đến hạn và quá hạn.
- Ghi kết quả sau khi gọi điện, họp hoặc chăm sóc.
- Cho phép tạo bước tiếp theo hoặc hủy hoạt động kèm lý do.
- Chuyển người phụ trách khi cần và lưu lịch sử.

**Kết quả cần đạt:** Hoạt động có người thực hiện, thời hạn và kết quả; chỉ được đánh dấu hoàn thành sau khi có thao tác xác nhận, không phải cứ đến giờ là tự hoàn thành.

### 3.5. Bàn giao cơ hội cho báo giá và xử lý hồ sơ trùng — CRM-FR-05

- Kiểm tra thông tin khách hàng và cơ hội trước khi bàn giao.
- Gửi thông tin cần thiết sang quy trình Sales/báo giá.
- Lưu mã tham chiếu để truy ngược báo giá về cơ hội.
- Kiểm tra hồ sơ có khả năng trùng trước khi hợp nhất.
- Hiển thị bản xem trước và các thông tin khác nhau giữa hai hồ sơ.
- Người có quyền chọn hồ sơ chính và xác nhận hợp nhất.
- Giữ liên kết của hoạt động, báo giá và chứng từ liên quan sau hợp nhất.
- Nếu phân hệ nhận bị tắt hoặc lỗi, giữ yêu cầu ở trạng thái chờ/lỗi để đối soát; không tự báo thành công.

**Kết quả cần đạt:** Không hợp nhất hai người chỉ vì cùng tên hoặc cùng công ty; không làm mất liên kết đến hoạt động và báo giá.

### 3.6. AI chấm xác suất chuyển đổi lead — CRM-FR-06

- Nhận snapshot dữ liệu lead tại thời điểm chấm, chỉ gồm dữ liệu được phép sử dụng.
- Kiểm tra dữ liệu đầu vào và thông tin còn thiếu.
- Tạo yêu cầu chấm điểm có mã theo dõi, phiên bản dữ liệu và phiên bản model.
- Chạy model do nhóm tự huấn luyện/vận hành nội bộ; không dùng API AI bên ngoài để thay phần tự huấn luyện.
- Trả về xác suất dự đoán, độ tin cậy, yếu tố ảnh hưởng và cảnh báo khi thiếu căn cứ.
- Nếu dữ liệu không đủ hoặc kết quả không chắc chắn, trả trạng thái chưa thể kết luận.
- Nhân viên có thể chấp nhận, sửa hoặc từ chối đề xuất và ghi lý do.
- Kết quả AI không tự chuyển lead thành qualified, không tự đóng lost và không thay đổi chứng từ khi chưa có người xác nhận.

**Các điểm cần kiểm tra theo đặc tả:** không dùng thông tin tương lai làm đầu vào; có checkpoint/model version; có hai baseline (Naive Bayes và logistic regression); có ít nhất hai ablation; đánh giá theo nhóm Classification, có metric/slices/CI; tối thiểu 30 ca tích hợp và phân tích ít nhất 20 lỗi model theo chuẩn AI của nhóm.

### 3.7. AI phát hiện lead/khách hàng có khả năng trùng — CRM-FR-07

- Nhận thông tin hồ sơ trong phạm vi người dùng được phép xem.
- Chuẩn hóa tên, công ty, email, số điện thoại và địa chỉ trước khi so sánh.
- Tìm hồ sơ ứng viên và xếp hạng mức độ có khả năng trùng.
- Hiển thị các trường trùng/khác, điểm tương đồng và bằng chứng.
- Nếu không đủ dữ liệu hoặc độ chắc chắn thấp, trả trạng thái cần kiểm tra.
- Người dùng xem trước, chọn chấp nhận hoặc từ chối đề xuất.
- Không tự xóa hoặc tự hợp nhất hồ sơ.
- Lưu người duyệt, thời điểm, quyết định và phiên bản dữ liệu/model.

**Các điểm cần kiểm tra theo đặc tả:** tên tiếng Việt có dấu/không dấu; email dùng chung; đổi số điện thoại; hai người cùng tên; khách hàng thuộc công ty con. Có hai baseline (Exact email/phone và Jaro-Winkler/fuzzy weighted rules), ít nhất hai ablation, đánh giá theo nhóm Ranking/semantic search, tối thiểu 30 ca tích hợp và phân tích ít nhất 20 lỗi model theo chuẩn AI của nhóm.

## 4. Quy tắc cần giữ trong toàn bộ phân hệ

1. Không gộp hồ sơ chỉ vì trùng tên hoặc cùng công ty.
2. Không để kết quả AI tự thay đổi trạng thái nghiệp vụ; phải có người xác nhận và kiểm tra quyền.
3. Mọi thao tác nhạy cảm cần lưu người thực hiện, thời điểm, trạng thái trước/sau và lý do.
4. Gửi lại cùng một yêu cầu không được tạo thêm hiệu ứng nghiệp vụ.
5. Kiểm tra quyền ở máy chủ, kể cả khi truy cập trực tiếp URL, xuất dữ liệu hoặc chạy tác vụ nền.
6. Khi nguồn dữ liệu hoặc quyền truy cập thay đổi, kết quả AI dựa trên snapshot cũ phải hết hiệu lực.
7. Khi tích hợp phân hệ khác bị lỗi, phải ghi nhận trạng thái chờ/thất bại để đối soát; không dùng dữ liệu giả để báo đã tích hợp thành công.
8. Những quy tắc chưa được giảng viên/Leader chốt phải ghi là nội dung cần xác nhận, không tự đặt ngưỡng hoặc hard-code.

## 5. Tình huống kiểm thử cơ bản

Các ca dưới đây là **kế hoạch kiểm thử**. Cột kết quả thực tế chỉ được điền sau khi chạy trên hệ thống. Không đánh dấu Pass nếu chưa có bằng chứng.

| Mã | Chức năng | Dữ liệu/thao tác kiểm tra | Kết quả mong đợi |
|---|---|---|---|
| CRM-01 | Tạo lead | Nhập đủ trường bắt buộc và lưu. | Lead được tạo, có nguồn và người phụ trách. |
| CRM-02 | Thiếu dữ liệu | Bỏ trống trường bắt buộc rồi lưu. | Hệ thống báo trường cần bổ sung. |
| CRM-03 | Trùng yêu cầu nhập | Gửi lại cùng một yêu cầu/định danh nguồn. | Không tạo lead thứ hai ngoài ý muốn. |
| CRM-04 | Email dùng chung | Hai người có cùng email nhưng thông tin khác nhau. | Đưa vào diện kiểm tra, không tự gộp. |
| CRM-05 | Phân công sai quyền | Nhân viên thử phân công ngoài quyền được cấp. | Máy chủ từ chối thao tác. |
| CRM-06 | Chuyển lead | Chuyển lead đủ điều kiện thành opportunity. | Opportunity liên kết đúng lead/khách hàng nguồn. |
| CRM-07 | Chuyển đổi lặp | Thực hiện lại thao tác chuyển đổi trên cùng lead. | Không tạo cơ hội/khách hàng trùng. |
| CRM-08 | Lead chưa đủ thông tin | Thử chuyển lead còn thiếu tiêu chí bắt buộc. | Không tự chuyển; hiển thị thông tin cần bổ sung. |
| CRM-09 | Cập nhật pipeline | Chuyển opportunity sang giai đoạn hợp lệ. | Giai đoạn và lịch sử được cập nhật. |
| CRM-10 | Hai người sửa cùng lúc | Hai tài khoản cập nhật cùng opportunity sang hai giai đoạn khác nhau. | Phát hiện xung đột; không ghi đè âm thầm. |
| CRM-11 | Đóng cơ hội thiếu căn cứ | Thử đánh dấu thắng/thua khi thiếu thông tin bắt buộc theo policy đã duyệt. | Yêu cầu bổ sung căn cứ/lý do. |
| CRM-12 | Tạo hoạt động | Tạo lịch gọi điện gắn với một khách hàng. | Hoạt động lưu đúng người, thời gian và hồ sơ liên kết. |
| CRM-13 | Hoạt động quá hạn | Để hoạt động qua hạn nhưng chưa xác nhận hoàn thành. | Vẫn ở trạng thái chưa hoàn thành/quá hạn. |
| CRM-14 | Tạo lịch lặp | Gửi lại cùng yêu cầu tạo hoạt động. | Không sinh hoạt động trùng. |
| CRM-15 | Ghi chú riêng | Người ngoài phạm vi được cấp quyền mở ghi chú. | Không xem được nội dung. |
| CRM-16 | Bàn giao báo giá | Gửi cơ hội hợp lệ sang Sales. | Có mã tham chiếu và theo dõi được trạng thái bàn giao. |
| CRM-17 | Phân hệ Sales lỗi | Làm lỗi phía nhận khi bàn giao. | CRM ghi nhận chờ/thất bại, không báo đã bàn giao thành công. |
| CRM-18 | Hợp nhất hồ sơ | Hai hồ sơ nghi trùng có activity/báo giá liên quan. | Có preview; sau khi duyệt, các tham chiếu vẫn đúng. |
| CRM-19 | Trùng tên, khác người | Hai người cùng tên nhưng email/điện thoại khác. | Không tự kết luận là cùng người. |
| CRM-20 | AI lead thiếu dữ liệu | Yêu cầu chấm điểm khi snapshot thiếu trường cần thiết. | Trả cảnh báo/abstain, không tạo điểm giả. |
| CRM-21 | AI lead dữ liệu hợp lệ | Chạy model với snapshot hợp lệ. | Có kết quả, model version, cutoff và yếu tố giải thích. |
| CRM-22 | AI lead dữ liệu cũ | Thay đổi lead sau khi tạo kết quả dự đoán. | Kết quả cũ hết hiệu lực hoặc yêu cầu chấm lại. |
| CRM-23 | AI lead model lỗi | Mô phỏng model timeout/down. | Job có trạng thái failed và mã theo dõi; CRM gốc vẫn dùng được. |
| CRM-24 | AI không tự chuyển trạng thái | Điểm AI cao nhưng lead thiếu điều kiện nghiệp vụ. | Lead không tự qualified hoặc tự chuyển cơ hội. |
| CRM-25 | AI tên có/không dấu | So sánh hai hồ sơ có cách viết tên khác nhau. | Trả danh sách ứng viên và bằng chứng; không tự gộp. |
| CRM-26 | AI email dùng chung | Hai người dùng chung email. | Cảnh báo cần review, không tự gộp. |
| CRM-27 | AI đổi số điện thoại | Một khách đổi số nhưng có thông tin khác liên quan. | Đưa ra đề xuất kèm trường khớp/khác. |
| CRM-28 | AI cùng công ty | Hai người khác nhau cùng công ty. | Không coi cùng công ty là đủ căn cứ hợp nhất. |
| CRM-29 | AI thiếu dữ liệu | Hồ sơ chỉ có tên, thiếu email/điện thoại/địa chỉ. | Trả cảnh báo thiếu dữ liệu hoặc abstain. |
| CRM-30 | AI model lỗi | Mô phỏng model không phản hồi. | Không thay đổi hồ sơ; ghi nhận job thất bại. |
| CRM-31 | Quyền qua URL trực tiếp | Tài khoản không quyền mở URL bản ghi. | Máy chủ từ chối truy cập. |
| CRM-32 | Thu hồi quyền | Thu hồi quyền khi đề xuất AI đang chờ duyệt. | Đề xuất không được áp dụng bằng quyền cũ. |

## 6. Kiểm thử riêng cho hai chức năng AI

Các ca CRM-20 đến CRM-30 chỉ là kiểm tra chức năng cơ bản, không thay thế bộ nghiệm thu AI đầy đủ.

Theo đặc tả, mỗi chức năng AI còn cần:
- Dữ liệu và nhãn có nguồn, có quyền sử dụng; chia tập dữ liệu chống leakage.
- Đủ quy mô dữ liệu tối thiểu và các nhóm tình huống khó theo `REQUIREMENTS.md` và `AI_REQUIREMENTS_STANDARD.md`.
- Model do nhóm tự huấn luyện/fine-tune, có train code, cấu hình, seed, checkpoint và checksum.
- Hai baseline và ít nhất hai ablation, so sánh trên cùng split/input/candidate pool.
- Metric chính/phụ, confidence interval, slices và phân tích lỗi.
- Ít nhất 30 ca tích hợp cho mỗi chức năng; phân tích ít nhất 20 lỗi model.
- Có kiểm tra chấp nhận/từ chối đề xuất, model down, timeout, retry, dữ liệu/quyền thay đổi và chạy lại từ checkout sạch.

Nếu nhóm chưa có dữ liệu đủ hoặc chưa qua các gate G0–G4, cần ghi rõ trạng thái pending/chưa đủ điều kiện; không tạo dữ liệu giả để tuyên bố đã nghiệm thu.

## 7. Những điểm cần Leader/giảng viên xác nhận

| Nội dung | Cần xác nhận |
|---|---|
| Phiên bản Odoo | Đã chốt: Odoo 19.0-20261215. Tất cả thành viên triển khai và kiểm thử trên cùng phiên bản này. |
| Edition và môi trường |Xác nhận phiên bản Odoo 19.0 Community, môi trường cài đặt và các thư viện phụ thuộc (dependencies) sử dụng trong quá trình triển khai. |
| Quy tắc qualification | Áp dụng tiêu chí Lead trong KAN-6. |
| Pipeline | Giai đoạn, điều kiện chuyển, lý do thắng/thua và quy trình mở lại. |
| Hợp nhất | Chỉ Manager được duyệt (KAN-6). Cần xác nhận cách chọn hồ sơ chính và xử lý chứng từ đang mở. |
| Consent | Bắt buộc lưu trạng thái đồng ý; chưa đồng ý thì loại khỏi AI (KAN-6). Cần xác nhận phạm vi dữ liệu được dùng. |
| AI | Ngưỡng, metric và các gate theo chuẩn AI phải được chốt trước khi train/test. |
Yêu cầu khai thác lead
•Lead / Tạo lead đã bật sẵn.
•Thêm các ô: Trang web, Điện thoại, Thuộc tính 1, Gửi tin / Ghi chú / Hoạt động.

## 8. Kết luận

Tài liệu này gom các chức năng theo từng luồng công việc và đưa ra những tình huống lỗi cơ bản để nhóm dùng làm checklist khi triển khai.

Phần test case hiện là kế hoạch kiểm thử, chưa phải báo cáo kết quả chạy thử. Khi nhóm thao tác trên Odoo, cần ghi lại kết quả thực tế, ảnh minh chứng hoặc log tương ứng. Những chức năng chưa có add-on, chưa tích hợp hoặc chưa có model/checkpoint cần để trạng thái pending, không ghi là hoàn thành.

Tài liệu cần được cập nhật sau khi Leader/giảng viên xác nhận các điểm còn mở ở mục 7.

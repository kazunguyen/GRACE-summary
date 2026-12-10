# Đồ thị chương trình và ví dụ truy hồi có giúp LLM trọng số mở xếp hạng hàm có lỗ hổng? Nghiên cứu tái lập có chẩn đoán GRACE trên Devign và ReVeal

## Tóm tắt

Nghiên cứu tái lập GRACE, phương pháp thêm đồ thị chương trình dạng văn bản và một ví dụ có nhãn được truy hồi vào prompt của mô hình ngôn ngữ để phát hiện lỗ hổng ở cấp hàm. Chúng tôi dùng một checkpoint trọng số mở, Qwen3-Coder-30B-A3B-Instruct lượng tử hóa Q4_K_M, trên tập kiểm thử chính thức của Devign và ReVeal (2.732 và 2.274 hàm), và đặt câu hỏi: đồ thị và ví dụ có giúp mô hình xếp các hàm có lỗ hổng lên cao hơn không. So với prompt chỉ có mã nguồn, prompt đầy đủ làm AUROC thay đổi −0,0100 (KTC 95% [−0,0280; 0,0078]) trên Devign và −0,0079 ([−0,0357; 0,0183]) trên ReVeal; cả hai khoảng đều loại trừ mức tăng 0,02. Kết luận về MCC phụ thuộc bộ ngưỡng: với ngưỡng đăng ký, khoảng của Devign vẫn cho phép mức tăng 0,03, còn với ngưỡng hồi cứu thì cả hai khoảng đều loại trừ mức này. Dù vậy, mô hình phản ứng với nhãn của ví dụ. Khi giữ nguyên mã của ví dụ và chỉ đảo nhãn, 20,28% dự đoán trên Devign và 10,69% trên ReVeal thay đổi tại ngưỡng B2 đã khóa, trong khi chạy lặp cùng một prompt không đổi dự đoán nào trong 5.006 hàm. Hồi quy logistic trên biểu diễn CodeT5 đóng băng cao hơn prompt đầy đủ 0,1593 MCC trên Devign và 0,1939 trên ReVeal với bản fit đã đăng ký (0,1534 và 0,1771 khi fit lại trên kho ví dụ đã làm sạch), dù AUROC của mô hình này chỉ đạt mốc 0,68 đã đăng ký trên ReVeal; tại ngưỡng chung, khoảng tin cậy của việc thêm điểm prompt vào mô hình meta có giám sát loại trừ mức tăng 0,02 MCC. Nhóm đã xem chỉ số kiểm thử của B0, B1 và B2 trước khi đăng ký nghiên cứu, nên các phép so này được báo cáo là phân tích trên dữ liệu đã có. Các kết luận chỉ áp dụng cho checkpoint, cách dựng prompt và hai bộ dữ liệu này.

**Từ khóa:** phát hiện lỗ hổng phần mềm, nghiên cứu tái lập có chẩn đoán, học trong ngữ cảnh, đồ thị chương trình, suy luận chọn lọc

## 1. Giới thiệu

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) phân loại từng hàm bằng cách đưa mã nguồn, đồ thị chương trình ở dạng văn bản và các ví dụ tương tự có nhãn vào mô hình ngôn ngữ. Lu và cộng sự báo cáo kết quả cải thiện với GPT-4 trên Devign (FFmpeg+Qemu), ReVeal và Big-Vul. Chúng tôi kiểm tra liệu kết quả đó có lặp lại với một mô hình trọng số mở có checkpoint và cấu hình suy luận được ghi lại hay không. Cụ thể, mỗi thành phần thêm vào prompt có giúp mô hình xếp các hàm có lỗ hổng lên cao hơn hay chủ yếu làm đổi tần suất dự đoán có lỗ hổng?

Chúng tôi bắt đầu từ prompt chỉ có mã nguồn, lần lượt thêm đồ thị của hàm mục tiêu và một ví dụ truy hồi. Các phép so sánh riêng thay đồ thị, mã ví dụ hoặc nhãn ví dụ. Chúng tôi cũng so bộ phát hiện này với các bộ phân loại có giám sát học từ nhãn của bộ dữ liệu. Cặp mô hình kết hợp kiểm tra điểm LLM có giúp ích sau khi truy vấn hay không. Thí nghiệm định tuyến kiểm tra khả năng nhận ra trước mẫu nào đáng truy vấn.

Bài báo có ba đóng góp. Thứ nhất, tái lập prompt GRACE trên một checkpoint trọng số mở có cấu hình được ghi lại, và báo cáo khoảng tin cậy bootstrap ghép cặp theo cụm trên toàn bộ tập kiểm thử chính thức của Devign và ReVeal. Thứ hai, tách riêng tác động của nhãn ví dụ: phép đảo nhãn giữ nguyên mã của hàm đích và của ví dụ, còn lượt chạy lặp cùng một prompt đo mức dự đoán tự thay đổi khi không có can thiệp nào. Thứ ba, báo cáo chất lượng xếp hạng (AUROC) tách khỏi quyết định tại một ngưỡng cụ thể (MCC và tỷ lệ dự đoán dương), để một prompt chỉ khiến mô hình đoán "có lỗ hổng" thường xuyên hơn không bị hiểu nhầm là phân biệt tốt hơn. Bộ artifact giữ cả ngưỡng đăng ký lẫn ngưỡng hồi cứu và dựng lại các bảng so sánh chẩn đoán từ điểm đã lưu.

## 2. Bối cảnh và công trình liên quan

Các bộ phát hiện dựa trên đồ thị như [Devign](https://arxiv.org/abs/1909.03496) và [ReVeal](https://arxiv.org/abs/2009.07235) học từ cấu trúc chương trình. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) đưa đồ thị dạng văn bản vào mô hình ngôn ngữ và truy hồi ví dụ theo độ tương tự. [Kaniewski và cộng sự](https://arxiv.org/abs/2609.37669) phân tích từng thành phần của các bộ phát hiện lỗ hổng có truy hồi và ghi nhận hiệu năng phụ thuộc vào mô hình nền và thiết lập đánh giá.

Các nghiên cứu về học trong ngữ cảnh đã đặt câu hỏi nhãn của ví dụ có quan trọng không. [Min và cộng sự](https://aclanthology.org/2022.emnlp-main.759/) nhận thấy thay nhãn đúng bằng nhãn ngẫu nhiên hầu như không làm đổi độ chính xác trên nhiều tác vụ phân loại, trong khi [Wei và cộng sự](https://arxiv.org/abs/2303.03846) nhận thấy các mô hình lớn hơn có thể làm theo nhãn bị đảo, ngược với tri thức sẵn có. Các nghiên cứu này không xét bài toán phát hiện lỗ hổng, và tác động của việc đảo nhãn khó diễn giải nếu không biết dự đoán tự thay đổi bao nhiêu khi không đổi gì. Chúng tôi chỉ đảo nhãn của ví dụ truy hồi, giữ nguyên mã của ví dụ, rồi so tỷ lệ thay đổi với một lượt chạy lặp cùng prompt tại cùng ngưỡng đã khóa (Mục 4.2). [Ding và cộng sự](https://arxiv.org/abs/2403.18624) ghi nhận nhiễu nhãn và hiện tượng trùng lặp giữa các tập của benchmark. Chúng tôi báo cáo kết quả trên cách chia chính thức và lặp lại phép so chính sau khi loại các hàm kiểm thử trùng với mã huấn luyện.

Các bộ phát hiện lỗ hổng thường được so bằng F1 hoặc độ chính xác tại một ngưỡng. Một con số như vậy gộp hai yếu tố: điểm số xếp các hàm có lỗ hổng lên trên tốt đến đâu, và mô hình đoán "có lỗ hổng" thường xuyên đến đâu. Trên benchmark có nhiều hàm mang nhãn lỗ hổng, một prompt làm tăng tỷ lệ dự đoán dương có thể làm tăng F1 mà không cải thiện xếp hạng; trên Devign, luôn đoán có lỗ hổng đã đạt F1 0,6295. Vì vậy chúng tôi báo AUROC cạnh MCC và tỷ lệ dự đoán dương tại các ngưỡng được nêu rõ (Mục 4.4). Biểu diễn [CodeT5](https://aclanthology.org/2021.emnlp-main.685/) đóng băng và các chỉ số mã tĩnh cho hai cách xây dựng mốc có giám sát. Khi có LLM làm bộ dự đoán thứ hai, bộ định tuyến phải quyết định có truy vấn hay không trước khi thấy điểm của nó. Chúng tôi đếm số lần mô hình được truy vấn sửa một lỗi của mô hình nền và số lần nó biến một dự đoán đúng thành sai.

## 3. Giao thức tái lập

### 3.1 Dữ liệu và cách chia tập

Chúng tôi dùng các tập dữ liệu chính thức của Devign và ReVeal, với nhãn có lỗ hổng là lớp dương. Tập xác thực gồm 2.732 hàm Devign và 2.273 hàm ReVeal. Tập kiểm thử gồm 2.732 hàm Devign (1.255 hàm mang nhãn có lỗ hổng) và 2.274 hàm ReVeal (230 hàm mang nhãn có lỗ hổng).

Chúng tôi lấy ví dụ từ tập huấn luyện. Khi làm sạch kho, chúng tôi bỏ các ví dụ trùng hẳn với hàm trong tập xác thực hoặc tập kiểm thử, giữ một đại diện cho mỗi nhóm trùng có nhãn nhất quán và bỏ nhóm có nhãn mâu thuẫn. Kho sau khi lọc có 21.691 ví dụ Devign và 17.636 ví dụ ReVeal. Để kiểm tra ảnh hưởng của trùng lặp, chúng tôi loại khỏi tập kiểm thử những hàm trùng hoặc gần trùng với mã huấn luyện. Hai mẫu được đánh dấu gần trùng nếu độ tương tự Jaccard trên các cụm 3 token từ 0,90 trở lên. Sau khi lọc, tập kiểm thử còn 2.472 hàm Devign và 1.978 hàm ReVeal. [Đăng ký và giao thức dữ liệu](https://osf.io/hpwyc/)

### 3.2 Mô hình, prompt và các nhánh thí nghiệm

Chúng tôi dùng Qwen3-Coder-30B-A3B-Instruct lượng tử hóa GGUF Q4_K_M với cửa sổ ngữ cảnh 8.192 token. Các lượt tham chiếu dùng `llama-cpp-python` 0.3.16 và giải mã tham lam. Ở vị trí đầu tiên của đầu ra, chúng tôi lấy logit `z₀` và `z₁` của hai token nhãn để tính `s = exp(z₁) / (exp(z₀) + exp(z₁))`. Chúng tôi kiểm tra riêng định dạng phản hồi thô và tính hợp lệ của điểm. Mục 3.5 nêu các ngoại lệ về môi trường chạy.

Trong prompt, mã của hàm mục tiêu đứng trước khối đồ thị và khối ví dụ. Vị trí cuối dành cho câu trả lời nhị phân. Mã mục tiêu dùng tối đa 3.000 token, còn đồ thị và ví dụ dùng tối đa 1.500 token mỗi khối. Chúng tôi chuyển đồ thị thuộc tính mã do Joern tạo sang dạng văn bản. B1 lấy tối đa 40 nút và 80 cạnh đầu tiên. Khi truy hồi ví dụ, chúng tôi dùng biểu diễn CodeT5 rồi xếp hạng lại ứng viên theo độ tương tự từ vựng và cú pháp. Nhãn đi kèm ví dụ lấy từ kho huấn luyện. Nhãn của hàm mục tiêu không xuất hiện trong prompt.

| Nhánh | Thay đổi prompt hoặc đối chứng |
|---|---|
| B0 | Mã nguồn mục tiêu và hướng dẫn tác vụ, làm mốc zero-shot. |
| B1 | B0 có thêm ngữ cảnh đồ thị đã tuần tự hóa. |
| B1-shuf | B1 dùng đồ thị của hàm khác, ghép trong phạm vi ±10% số nút và cùng ngân sách đồ thị. Seed 42 là phép so ghép cặp chính. |
| B1-full | Tuần tự hóa đồ thị để lấp đầy ngân sách đồ thị, được diễn giải cùng lịch sử trình dựng prompt ở §3.5. |
| B2 | B1 có thêm một ví dụ được truy hồi và nhãn huấn luyện của ví dụ đó. |
| B2-rand | B1 có thêm một ví dụ được chọn ngẫu nhiên và nhãn huấn luyện. |
| B2-nolabel | B2 nhưng bỏ nhãn ví dụ. |
| B2-labelonly | B2 nhưng bỏ mã ví dụ và giữ nhãn ví dụ. |
| B2-flip | B2 nhưng đảo nhãn ví dụ. |
| B2-rep | Chạy lặp B2 với cùng prompt và thẻ cache repeat được cô lập. |
| B1-H2 và nhóm B3 | Các biến thể đồ thị tập trung vào bằng chứng và cặp tương phản, được báo cáo là thăm dò. |

B1 thêm đồ thị vào B0. B2 thêm ví dụ truy hồi có nhãn vào B1. Các đối chứng cho phép thay đồ thị, thay mã hoặc nhãn ví dụ, hoặc chạy lại cùng prompt để kiểm tra độ ổn định của dự đoán.

![Sơ đồ các nhánh thực nghiệm](figures/protocol_vi.png)

*Sơ đồ giao thức. Chuỗi chính lần lượt thêm từng thành phần vào prompt.*

### 3.3 Mốc có giám sát và suy luận chọn lọc

Cấu hình SUP-LR dùng trong đăng ký ban đầu huấn luyện hồi quy logistic trên embedding CodeT5 cố định 768 chiều của toàn bộ tập huấn luyện, với dung sai 10⁻⁴. Phân tích độ nhạy huấn luyện lại mô hình trên kho ví dụ đã làm sạch với dung sai 10⁻⁸. Mỗi cấu hình chọn ngưỡng trên validation. SUP-MLP dùng cùng embedding với một tầng ẩn 128 nút. SUP-METRIC dùng hồi quy logistic trên 26 chỉ số tĩnh của mã nguồn. Bảng chính báo cáo seed 42, còn hồ sơ tái lập lưu kết quả của seed 43 và 44. ALL-0 và ALL-1 luôn dự đoán một lớp cho mọi hàm. Để đối chiếu số ca sửa đúng, chúng tôi dùng một bộ dự đoán ngẫu nhiên Bernoulli có xác suất dự đoán lớp dương bằng tỷ lệ của LLM.

Hai mô hình kết hợp dùng hồi quy logistic với 34 đặc trưng nền và 3 fold phân tầng theo nhóm. P_pre chỉ dùng đặc trưng có sẵn trước khi truy vấn LLM. P_post bổ sung điểm B2, cờ điểm hợp lệ và các tương tác với dự đoán của mô hình nền. Khi điểm LLM không hợp lệ, cả hai phép phân tích dùng quyết định của P_pre. Trong phép so tại ngưỡng chung, chúng tôi chọn ngưỡng từ điểm dự đoán ngoài fold của P_pre trên tập xác thực rồi áp dụng cho cả hai mô hình. Chúng tôi cũng so hai mô hình tại các ngưỡng chọn riêng.

Trong thí nghiệm định tuyến, H3-B là bộ phân loại mặc định. Chúng tôi so bộ định tuyến theo lợi ích dự kiến học trên tập xác thực, bộ định tuyến theo độ tin cậy, cách chọn ngẫu nhiên với 20 seed và một đối chứng lý tưởng (oracle) dùng nhãn kiểm thử để tìm những ca LLM có thể sửa. Trong mỗi bộ dữ liệu, các phương án có cùng ngân sách truy vấn. Một ca được sửa khi LLM dự đoán đúng ở mẫu mà mô hình nền dự đoán sai. Một ca phát sinh lỗi khi LLM thay dự đoán đúng của mô hình nền bằng dự đoán sai.

### 3.4 Chỉ số và suy luận thống kê

Chúng tôi tính AUROC từ điểm liên tục và dùng average precision (AP, ghi là AUPRC trong bảng) để tóm tắt đường cong precision–recall. MCC, độ chính xác cân bằng (BA), F1 và tỷ lệ dự đoán dương được tính tại các ngưỡng đã định. Khi so tỷ lệ dự đoán dương, tất cả các nhánh dùng ngưỡng 0,5. Trên tập xác thực, chúng tôi chọn ngưỡng có MCC cao nhất trong lưới 0,01 đến 0,99, bước 0,01. Nếu nhiều ngưỡng cùng đạt MCC cao nhất, chọn ngưỡng gần 0,5 nhất. B2-flip và B2-rep dùng ngưỡng của B2. Với B0/B1, chúng tôi đánh giá riêng bộ ngưỡng đăng ký và bộ ngưỡng hiệu chỉnh hồi cứu.

Chúng tôi ghép điểm theo ID kiểm thử và tính khoảng tin cậy phân vị 95% từ 5.000 lượt bootstrap ghép cặp theo cụm (seed 20261117). Đơn vị lấy mẫu lại là commit trên Devign (2.068 cụm kiểm thử) và mã băm tệp nguồn trên ReVeal (646 cụm). Biên cải thiện là 0,02 AUROC và 0,03 MCC cho các phép so prompt, 0,15 MCC cho SUP-LR so với B2, và 0,02 MCC cho phép so hai mô hình kết hợp. Kết luận theo biên dựa trên khoảng tin cậy. Kiểm định McNemar hai phía so lỗi phân loại ghép cặp tại ngưỡng của từng hàng MCC. Giá trị p McNemar kiểm định chênh lệch lỗi ghép cặp, không phải kiểm định ΔMCC. Hai arm có thể dùng ngưỡng riêng và tỷ lệ dự đoán dương khác nhau. Bảng B dùng p Holm của PA1 theo họ 22 phép cho mỗi bộ ngưỡng B0/B1. Họ này gồm cả hai phép thăm dò B2/B3 và B1/B1-H2, cùng phép so P_pre/P_post ở hai ngưỡng riêng chọn trên tập xác thực. Phép so P_pre/P_post đánh giá dự đoán sau truy vấn. H5.3 đánh giá quyết định gọi mô hình trước truy vấn ở một ngân sách cố định. Bộ công cụ hiệu chỉnh theo 18 phép có kết quả, nên p Holm có thể khác.

### 3.5 Đăng ký, mức độ tiếp xúc và sai lệch

Trước khi đăng ký, nhóm đã xem MCC và AUROC trên tập kiểm thử của B0, B1 và B2 ở cả hai bộ dữ liệu, cùng nhãn thô B2-flip của 230 hàm kiểm thử Devign (lượt I-06). Lượt B2-flip báo cáo trong bài chạy lại 5 trong 230 hàm này và giữ 225 hàm. Lượt chạy trên tập kiểm thử của mọi nhánh khác, các mốc có giám sát, các mô hình meta và phân tích định tuyến đều diễn ra sau khi đăng ký (lượt suy luận B2-rand trên tập xác thực đã bắt đầu trước đó). Vì vậy, các phép so giữa B0, B1 và B2 được xem là phân tích trên dữ liệu đã có; Bảng A–C ghi rõ nhánh nào đã được xem, và mọi kết quả phụ thuộc ngưỡng được báo theo cả bộ ngưỡng đăng ký lẫn bộ ngưỡng hồi cứu. [Đăng ký OSF](https://osf.io/hpwyc/) · [Bảng kê tiếp xúc](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Hạng mục | Hệ quả khi diễn giải |
|---|---|
| Ngưỡng B0/B1 | Tính lại trên toàn bộ validation diễn ra sau khi đã tiếp xúc test. Chúng tôi giữ các giá trị đăng ký ban đầu và ghi kết quả dùng giá trị cập nhật là hồi cứu. |
| Trình dựng prompt B1-full | Sau khi tiếp xúc tập kiểm thử, chúng tôi sửa trình dựng prompt cho lượt test. Hai phiên bản test khác nhau ở 4.753/5.006 prompt. Bản sửa tái tạo đúng phần đồ thị của cả 5.005 prompt xác thực, nên lượt test đã sửa giữ ngưỡng 0,99 trên Devign và 0,01 trên ReVeal. [Kiểm toán trình dựng prompt](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seed 42/43 | Mỗi lượt gộp bản ghi từ hai cấu hình môi trường chạy. Cả hai dùng SciPy 1.16.3. Seed 44 dùng một cấu hình cho toàn bộ tập kiểm thử ReVeal và cho cùng kết luận theo biên AUROC. Chưa có phép so cùng ID và prompt giữa hai cấu hình. |
| B2-nolabel, B2-labelonly và B2-rep trên tập kiểm thử | Đã đối chiếu bản ghi, mô hình, điểm số và log của sáu tiến trình. Bằng chứng về việc nạp các lớp lên GPU và hồ sơ môi trường của chính các tiến trình này còn thiếu. [Kiểm toán môi trường chạy](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |
| Điểm B2 trong Step 6 | Lượt phân tích Step 6 đầu tiên dùng bản ghi B2 từ trước khi sửa kho ví dụ, đợt sửa này thay ví dụ truy hồi của 28 hàm xác thực và 38 hàm kiểm thử Devign. Chúng tôi chạy lại Step 6 với điểm B2 đã sửa. Ước lượng trên Devign đổi ở chữ số thập phân thứ ba, không phán quyết nào đổi; ReVeal không bị ảnh hưởng. Mục 4.5 và Phụ lục C báo cáo lượt chạy lại. Phép kiểm số ca sửa của H5.3 dùng phân vị 95% như bản đăng ký; mã phân tích từng dùng phân vị 97,5%, và tiêu chí đạt ở cả hai mức. [Nhật ký thay đổi](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| Tập huấn luyện của SUP-LR | Mốc SUP-LR đầu tiên được fit trên tập train trước khi làm sạch kho. Chúng tôi fit lại trên kho ví dụ đã làm sạch dùng cho truy hồi, để mốc và prompt dùng cùng dữ liệu huấn luyện. Bộ giải cũng được chạy đến hội tụ (tol 10⁻⁸ thay cho mặc định 10⁻⁴), vì nghiệm dừng sớm phụ thuộc thứ tự dòng và máy chạy. Ngưỡng được chọn lại trên tập xác thực (Devign 0,36, ReVeal 0,15). Việc fit lại diễn ra sau khi đã tiếp xúc tập kiểm thử. Ước lượng MCC của SUP-LR − B2 đổi từ 0,1593 thành 0,1534 trên Devign và từ 0,1939 thành 0,1771 trên ReVeal. Trong bốn cách kết hợp tập huấn luyện và tol, chỉ cách dùng kho đã làm sạch với tol 10⁻⁴ cho ước lượng Devign dưới biên 0,15 (0,1425); gói tái lập báo cáo đủ bốn cách. Bảng A và B đặt bản fit đã đăng ký cạnh bản fit lại. Step 6 (Mục 4.5) vẫn dùng đặc trưng của mốc ban đầu. [Nhật ký thay đổi](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| B1-H2 và nhóm B3 | và cặp tương phản là thăm dò theo Phương án 1. Cấu hình B3 được báo cáo dùng một cặp ví dụ cố định cho mỗi bộ dữ liệu. |
| Phạm vi bài hội thảo | Giai đoạn 2 sẽ đánh giá đầy đủ mức độ liên quan về cơ chế và phân xử nhãn. Đợt chấm A/B 30 ca cung cấp kết quả mô tả. |

## 4. Kết quả

### 4.1 Tái lập (RQ1)

Khoảng tin cậy của ΔAUROC loại trừ mức tăng 0,02 khi so B2 với B0 trên cả hai bộ dữ liệu. Chênh lệch là −0,0100 [−0,0280; 0,0078] trên Devign và −0,0079 [−0,0357; 0,0183] trên ReVeal (KTC 95%). Với ngưỡng đăng ký, khoảng MCC của Devign vẫn cho phép mức tăng 0,03, còn khoảng của ReVeal loại trừ mức tăng này. Khi dùng ngưỡng hiệu chỉnh hồi cứu, cả hai khoảng MCC đều loại trừ mức tăng đó. Chỉ số kiểm thử của cả B0 và B2 đã được xem trước khi đăng ký, nên phép so này là phân tích trên dữ liệu đã có, không phải kiểm định tiến cứu.

**Bảng A. Chỉ số kiểm thử của một số nhánh, seed 42 cho các mô hình.** MCC được ghi theo bộ ngưỡng đăng ký và bộ ngưỡng hồi cứu, ngưỡng nằm trong ngoặc. Hai bộ chỉ khác nhau ở B0 và B1; B2 và SUP-LR dùng ngưỡng đã khóa trên tập xác thực ở cả hai cột. Chỉ số kiểm thử của B0, B1 và B2 đã được xem trước khi đăng ký (Mục 3.5). Cột F1 dùng quy tắc chung 0,5. ALL-0 luôn dự đoán âm, ALL-1 luôn dự đoán dương, còn RAND(p) dự đoán dương với xác suất bằng tỷ lệ mẫu dương trên tập kiểm thử. Dấu gạch ngang chỉ những chỉ số mà bản xuất để trống. *Nguồn:* tệp `table_A_metrics.csv` của kit trong `tables_prereg/` (đăng ký) và `tables_corrected/` (hồi cứu) tại commit bc4b745. SUP-LR được ghi cho bản fit đã đăng ký (toàn bộ tập train, tol 10⁻⁴) và bản fit lại trên kho ví dụ đã làm sạch với bộ giải chạy đến hội tụ (tol 10⁻⁸; Mục 3.5). Hình 1 dùng bản fit lại. *Nguồn bản fit lại:* `reproduction/donor_sup_tol1e8_20261207/anchor/sup_lr_table_a.json`.

| Nhánh | Devign AUROC | Devign AUPRC | MCC Devign theo ngưỡng đăng ký (τ) | MCC Devign theo ngưỡng hồi cứu (τ) | Devign F1 @ 0,5 | ReVeal AUROC | ReVeal AUPRC | MCC ReVeal theo ngưỡng đăng ký (τ) | MCC ReVeal theo ngưỡng hồi cứu (τ) | ReVeal F1 @ 0,5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL-0 | — | — | — | — | 0,0000 | — | — | — | — | 0,0000 |
| ALL-1 | — | — | — | — | 0,6295 | — | — | — | — | 0,1837 |
| RAND(p) | — | — | — | — | 0,4594 | — | — | — | — | 0,1011 |
| B0 | 0,5405 | 0,5153 | 0,0292 (0,08) | 0,0922 (0,98) | 0,5042 | 0,5740 | 0,1260 | 0,0856 (0,44) | 0,0874 (0,30) | 0,2019 |
| B1 | 0,5335 | 0,5023 | 0,0641 (0,88) | 0,0788 (0,98) | 0,4943 | 0,5841 | 0,1238 | 0,0532 (0,74) | 0,0523 (0,63) | 0,1795 |
| B2 | 0,5305 | 0,4856 | 0,0597 (0,70) | 0,0597 (0,70) | 0,5592 | 0,5662 | 0,1221 | 0,0645 (0,12) | 0,0645 (0,12) | 0,1959 |
| SUP-LR, fit đăng ký | 0,6559 | 0,6321 | 0,2190 (0,37) | 0,2190 (0,37) | 0,5434 | 0,7709 | 0,2841 | 0,2584 (0,15) | 0,2584 (0,15) | 0,2323 |
| SUP-LR, fit lại | 0,6566 | 0,6335 | 0,2131 (0,36) | 0,2131 (0,36) | 0,5414 | 0,7435 | 0,2657 | 0,2415 (0,15) | 0,2415 (0,15) | 0,2364 |

**Bảng B. Một số phép so ghép cặp trên tập kiểm thử.** Bảng ghi chiều chênh lệch, KTC 95% từ bootstrap ghép cặp theo cụm và kết luận của PA1 theo biên δ. Các hàng MCC có p McNemar hai phía và p hiệu chỉnh Holm. Với các cặp dùng cùng ngưỡng ở cả hai bộ, bảng ghi p Holm theo họ hiệu chỉnh hồi cứu. AUROC tính từ điểm liên tục. Các hàng trong bảng có 0 lượt bootstrap suy biến. *Chiều lấy hiệu:* Δ là nhánh thứ nhất trừ nhánh thứ hai, theo đúng thứ tự ghi ở cột phép so. *Ngưỡng:* “đăng ký” và “hồi cứu” là hai bộ ngưỡng của B0/B1; “đã khóa” là ngưỡng xác thực của từng nhánh, giữ nguyên khi chấm kiểm thử; AUROC không cần ngưỡng. *Holm:* cột `mcnemar_p_holm_available_*`, hiệu chỉnh 22 phép so MCC (11 phép mỗi bộ dữ liệu) trong từng bộ ngưỡng. *Nguồn:* [sổ PA1 `contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) tại commit bc4b745, các dòng phân vùng `full` và seed 42; sổ lưu Δ theo chiều `arm_b − arm_a`. Cột *Đã xem trước khi đăng ký* ghi các nhánh mà nhóm đã xem MCC và AUROC trên tập kiểm thử trước khi đăng ký OSF. Phép so giữa hai nhánh như vậy là phân tích trên dữ liệu đã có. Bộ ngưỡng hồi cứu được chọn trên tập xác thực sau lần tiếp xúc này. Các dòng SUP-LR ghi bản fit đã đăng ký (nguồn ở trên) và bản fit lại trên kho ví dụ đã làm sạch (`reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`).

| Phép so | Chỉ số và ngưỡng | Devign Δ [KTC 95%] và kết luận | Devign p thô / Holm | ReVeal Δ [KTC 95%] và kết luận | ReVeal p thô / Holm | Đã xem trước khi đăng ký |
|---|---|---|---:|---|---:|---|
| B2 − B0 | AUROC | −0,0100 [−0,0280; 0,0078] · Loại trừ mức tăng ≥ δ | — / — | −0,0079 [−0,0357; 0,0183] · Loại trừ mức tăng ≥ δ | — / — | Cả hai nhánh |
| B2 − B0 | MCC, đăng ký | +0,0306 [−0,0080; 0,0681] · Chưa đủ bằng chứng | 0,0070 / 0,0633 | −0,0211 [−0,0634; 0,0207] · Loại trừ mức tăng ≥ δ | < 10⁻⁴ / < 10⁻⁴ | Cả hai nhánh |
| B2 − B0 | MCC, hồi cứu | −0,0325 [−0,0750; 0,0106] · Loại trừ mức tăng ≥ δ | 0,0012 / 0,0132 | −0,0229 [−0,0630; 0,0153] · Loại trừ mức tăng ≥ δ | < 10⁻⁴ / < 10⁻⁴ | Cả hai nhánh |
| B2 − B2-rand | AUROC | −0,0013 [−0,0158; 0,0140] · Loại trừ mức tăng ≥ δ | — / — | −0,0143 [−0,0352; 0,0064] · Loại trừ mức tăng ≥ δ | — / — | Chỉ B2 |
| B2 − B2-rand | MCC, ngưỡng khóa | +0,0254 [−0,0152; 0,0673] · Chưa đủ bằng chứng | 0,1930 / 0,8045 | +0,0192 [−0,0299; 0,0675] · Chưa đủ bằng chứng | < 10⁻⁴ / < 10⁻⁴ | Chỉ B2 |
| B2-nolabel − B1 | AUROC | −0,0066 [−0,0183; 0,0052] · Loại trừ mức tăng ≥ δ | — / — | −0,0120 [−0,0288; 0,0049] · Loại trừ mức tăng ≥ δ | — / — | Chỉ B1 |
| B2-nolabel − B1 | MCC, đăng ký | −0,0123 [−0,0437; 0,0181] · Loại trừ mức tăng ≥ δ | 0,2836 / 0,6513 | +0,0303 [−0,0132; 0,0733] · Chưa đủ bằng chứng | < 10⁻⁴ / < 10⁻⁴ | Chỉ B1 |
| B2-nolabel − B1 | MCC, hồi cứu | −0,0270 [−0,0587; 0,0058] · Loại trừ mức tăng ≥ δ | 0,0170 / 0,1193 | +0,0312 [−0,0130; 0,0755] · Chưa đủ bằng chứng | < 10⁻⁴ / < 10⁻⁴ | Chỉ B1 |
| B2-labelonly − B1 | AUROC | +0,0128 [0,0050; 0,0204] · Chưa đủ bằng chứng | — / — | +0,0165 [0,0041; 0,0294] · Chưa đủ bằng chứng | — / — | Chỉ B1 |
| B1 − B0 | AUROC | −0,0070 [−0,0197; 0,0057] · Loại trừ mức tăng ≥ δ | — / — | +0,0101 [−0,0092; 0,0287] · Chưa đủ bằng chứng | — / — | Cả hai nhánh |
| B1 − B0 | MCC, đăng ký | +0,0349 [−0,0084; 0,0759] · Chưa đủ bằng chứng | < 10⁻⁴ / 0,0010 | −0,0324 [−0,0708; 0,0049] · Loại trừ mức tăng ≥ δ | < 10⁻⁴ / < 10⁻⁴ | Cả hai nhánh |
| B1 − B0 | MCC, hồi cứu | −0,0134 [−0,0459; 0,0183] · Loại trừ mức tăng ≥ δ | 0,4159 / 1,0000 | −0,0351 [−0,0743; 0,0014] · Loại trừ mức tăng ≥ δ | < 10⁻⁴ / < 10⁻⁴ | Cả hai nhánh |
| B1 − B1-shuf | AUROC | −0,0096 [−0,0233; 0,0041] · Loại trừ mức tăng ≥ δ | — / — | +0,0064 [−0,0161; 0,0296] · Chưa đủ bằng chứng | — / — | Chỉ B1 |
| B1 − B1-shuf | MCC, đăng ký | −0,0207 [−0,0600; 0,0198] · Loại trừ mức tăng ≥ δ | 0,1303 / 0,6513 | +0,0154 [−0,0220; 0,0547] · Chưa đủ bằng chứng | < 10⁻⁴ / < 10⁻⁴ | Chỉ B1 |
| B1 − B1-shuf | MCC, hồi cứu | −0,0060 [−0,0426; 0,0322] · Chưa đủ bằng chứng | 0,7263 / 1,0000 | +0,0145 [−0,0250; 0,0559] · Chưa đủ bằng chứng | < 10⁻⁴ / < 10⁻⁴ | Chỉ B1 |
| SUP-LR − B2 | MCC, ngưỡng khóa, fit đăng ký | +0,1593 [0,0952; 0,2267] · Mức tăng đạt δ | < 10⁻⁴ / < 10⁻⁴ | +0,1939 [0,1136; 0,2714] · Mức tăng đạt δ | < 10⁻⁴ / < 10⁻⁴ | Chỉ B2 |
| SUP-LR − B2 | MCC, ngưỡng khóa, fit lại | +0,1534 [0,0891; 0,2206] · Mức tăng đạt δ | < 10⁻⁴ / < 10⁻⁴ | +0,1771 [0,1048; 0,2493] · Mức tăng đạt δ | < 10⁻⁴ / < 10⁻⁴ | Chỉ B2 |

MCC của B2 thấp hơn 0,15 trên cả hai tập kiểm thử. Trên Devign, F1 của B2 là 0,5592 ở ngưỡng chung 0,5 (Bảng A) và 0,5485 ở ngưỡng B2 đã khóa. Mốc luôn dự đoán có lỗ hổng đạt F1 0,6295. Trong phép so chính của bài gốc, Lu và cộng sự báo cáo F1 là 0,6511 trên FFmpeg+Qemu và 0,4313 trên ReVeal. Các số đó đến từ một mô hình và mẫu đánh giá khác. Phép so B2−B0 ở đây dùng cùng mô hình và cùng ID kiểm thử. [Bài báo GRACE gốc](https://doi.org/10.1016/j.jss.2024.112031)

![Đường cong ROC trên Devign](figures/fig_roc_devign.png)
![Đường cong ROC trên ReVeal](figures/fig_roc_reveal.png)

*Hình 1. Đường cong ROC của một số nhánh prompt và mốc logistic có giám sát trên từng tập test chính thức. Đường chéo biểu thị khả năng xếp hạng ngẫu nhiên.*

### 4.2 Tác động của ví dụ (RQ2)

Ở ngưỡng B2 đã khóa, đảo nhãn ví dụ cho độ nhạy ròng 20,28 điểm phần trăm [18,75; 21,76] trên Devign và 10,69 [9,15; 12,25] trên ReVeal (KTC 95%). Số dự đoán đổi lần lượt là 554 và 243. Chạy lặp B2 không làm đổi dự đoán nào trên 5.006 hàm. Khoảng tin cậy của Devign nằm trên mốc 15 điểm phần trăm, còn khoảng của ReVeal nằm dưới mốc này.

**Bảng C. Độ nhạy với nhãn ví dụ tại ngưỡng B2 đã khóa.** Khoảng tin cậy tính cho thay đổi ròng theo điểm phần trăm, bằng tỷ lệ thay đổi khi đảo nhãn trừ tỷ lệ thay đổi khi chạy lặp. *Ngưỡng:* ngưỡng xác thực đã khóa của B2, được B2-flip và B2-rep kế thừa; một thay đổi là một dự đoán khác với dự đoán của B2 tại ngưỡng đó. *Nguồn:* [sổ PA1 `sensitivity.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/sensitivity.csv) tại commit bc4b745, các dòng phân vùng `full` và mode `locked_B2`. Tệp `table_C_sensitivity.csv` của kit dùng ngưỡng chung 0,5 nên cho số khác. Chỉ số kiểm thử của B2 đã được xem trước khi đăng ký. Trong 2.732 dự đoán B2-flip trên Devign, 225 dự đoán lấy từ một lượt chạy trước đăng ký mà nhóm đã xem nhãn thô; các dự đoán B2-flip còn lại trên Devign, toàn bộ B2-flip trên ReVeal và B2-rep được tạo sau khi đăng ký.

| Bộ dữ liệu | N | Ngưỡng B2 | Số đổi khi đảo nhãn | Số đổi khi lặp | Điểm phần trăm ròng [KTC 95%] |
|---|---:|---:|---:|---:|---:|
| Devign | 2.732 | 0,70 | 554 | 0 | 20,28 [18,75; 21,76] |
| ReVeal | 2.274 | 0,12 | 243 | 0 | 10,69 [9,15; 12,25] |

Trong hai phép so B2−B2-rand và B2-nolabel−B1, cận trên của KTC cho ΔAUROC đều dưới 0,02 trên cả hai bộ dữ liệu (Bảng B). Trên ReVeal, phép so ở seed 44 dùng một cấu hình môi trường chạy và cho ΔAUROC B2−B2-rand là −0,0087 [−0,0304; 0,0142]. B2-labelonly cao hơn B1 0,0128 [0,0050; 0,0204] AUROC trên Devign và 0,0165 [0,0041; 0,0294] trên ReVeal. Cả hai ước lượng điểm đều dưới 0,02. 

Theo H2.2 đã đăng ký, B2-labelonly phải phục hồi ít nhất 80% phần tăng AUROC từ B1 lên B2. Chênh lệch B2 trừ B1 là −0,0030 trên Devign (KTC 95% từ −0,0186 đến 0,0122) và −0,0179 trên ReVeal (từ −0,0400 đến 0,0041). Vì hai ước lượng đều âm và hai khoảng đều chứa 0, tỷ lệ phục hồi có mẫu số gần 0 và khó diễn giải theo nghĩa “phần tăng” dự kiến. Trong một phân tích bổ sung sau đăng ký, chúng tôi đánh giá mức tương đương giữa B2-labelonly và B2 với biên 0,02 AUROC. Cận trên của độ chênh tuyệt đối là 0,0345 trên Devign và 0,0588 trên ReVeal. Cả hai vượt biên, nên phân tích này chưa xác lập được tính tương đương. Hai thành phần khác của H2.2 đạt tiêu chí về cận trên AUROC đã quy định.


### 4.3 Tác động của đồ thị (RQ3)

Thêm đồ thị vào B0 làm AUROC thay đổi −0,0070 [−0,0197; 0,0057] trên Devign và +0,0101 [−0,0092; 0,0287] trên ReVeal (KTC 95%). Chỉ Devign loại trừ mức tăng 0,02. Phép so B1−B1-shuf cho cùng kết luận trên từng bộ dữ liệu (Bảng B). B1-full đạt AUROC 0,5311 trên Devign và 0,5782 trên ReVeal, so với 0,5335 và 0,5841 của B1. Lượt kiểm thử B1-full dùng trình dựng prompt đã sửa, tái tạo đúng các prompt xác thực dùng để chọn ngưỡng (Mục 3.5). Vì việc sửa diễn ra sau khi đã tiếp xúc tập kiểm thử, phép so này chỉ được báo cáo ở mức mô tả, không kèm khoảng tin cậy. Phụ lục B trình bày B1-H2 theo nhóm có và thiếu bằng chứng.

### 4.4 Xếp hạng và điểm hoạt động (RQ4)

Thêm ví dụ truy hồi làm tăng tỷ lệ dự đoán dương tại ngưỡng chung 0,5. KTC của ΔAUROC B2−B1 đều chứa 0 (Devign −0,0030 [−0,0186; 0,0122], ReVeal −0,0179 [−0,0400; 0,0041]). Tỷ lệ dự đoán dương tăng từ 46,63% lên 65,08% trên Devign và từ 27,13% lên 46,00% trên ReVeal. AUROC cao nhất trong các nhánh LLM là 0,6005 ở B2-labelonly trên ReVeal, dưới mốc 0,62.

![Điểm hoạt động trên Devign](figures/fig_operating_points_devign.png)
![Điểm hoạt động trên ReVeal](figures/fig_operating_points_reveal.png)

*Hình 2. Tỷ lệ dự đoán dương và MCC tại quy tắc quyết định chung 0,5 cho các nhánh prompt seed 42. Mỗi biểu đồ ứng với một bộ dữ liệu.*

### 4.5 Mốc có giám sát và giá trị bổ sung (RQ5)

Với bản fit đã đăng ký, SUP-LR cao hơn B2 0,1593 MCC [0,0952; 0,2267] trên Devign và 0,1939 [0,1136; 0,2714] trên ReVeal (KTC 95%). Sau khi fit lại trên kho ví dụ đã làm sạch, chênh lệch là 0,1534 [0,0891; 0,2206] và 0,1771 [0,1048; 0,2493] MCC, và 0,1261 [0,0872; 0,1674] và 0,1773 [0,1219; 0,2322] AUROC. Mọi khoảng tin cậy đều nằm xa trên 0. AUROC của SUP-LR là 0,6559 (fit đăng ký) và 0,6566 (fit lại) trên Devign, 0,7709 và 0,7435 trên ReVeal; chỉ ReVeal đạt tiêu chí AUROC riêng là 0,68. Các ước lượng MCC đều sát biên 0,15 và khoảng tin cậy rộng, nên chúng tôi không coi bản thân biên này là yếu tố quyết định: qua bốn cách fit SUP-LR trong gói tái lập, ước lượng trên Devign dao động từ 0,1425 đến 0,1593. Khi thêm điểm B2 vào bộ đặc trưng của P_pre, các khoảng tin cậy tại ngưỡng chung loại trừ mức tăng MCC 0,02 (Bảng D).

**Bảng D. Giá trị của điểm B2 sau truy vấn.** Hai mô hình trong mỗi hàng dùng cùng ngưỡng, được chọn từ dự đoán của P_pre trên tập xác thực.

| Bộ dữ liệu | τ chung | MCC P_pre | MCC P_post | ΔMCC P_post − P_pre [KTC 95%] |
|---|---:|---:|---:|---:|
| Devign | 0,53 | 0,2866 | 0,2850 | −0,0016 [−0,0107; 0,0075] |
| ReVeal | 0,20 | 0,3769 | 0,3690 | −0,0078 [−0,0169; −0,0010] |

Khi áp dụng ngưỡng đã chọn trên validation của P_pre cho cả hai mô hình, ΔMCC(P_post − P_pre) là −0,0016 trên Devign và −0,0078 trên ReVeal. Kết quả xếp hạng trên cùng các hàm cũng ít thay đổi. ΔAUROC là −0,0015 trên Devign (KTC 95% từ −0,0040 đến 0,0012) và −0,0004 trên ReVeal (từ −0,0017 đến 0,0009). Kết quả này áp dụng cho việc bổ sung một điểm B2 vào mô hình nền đã đăng ký. Trong phân tích độ nhạy dùng ngưỡng riêng cho từng mô hình, cận trên KTC của ΔMCC trên ReVeal là 0,0260, nên vẫn cho phép mức tăng 0,02.


So với H3-B trên toàn bộ tập kiểm thử, B2 sửa 400 lỗi và gây thêm 716 lỗi trên Devign. Trên ReVeal, B2 sửa 164 lỗi và gây thêm 875 lỗi. Theo bản đăng ký, mốc so sánh là phân vị 95% của số ca sửa được nhờ bộ dự đoán ngẫu nhiên có cùng tỷ lệ dự đoán dương: 464,0 trên Devign và 173,3 trên ReVeal. Số ca B2 sửa được không vượt mốc này ở cả hai bộ dữ liệu. Trên Devign, phương án luôn đoán âm sửa 764 ca và gây thêm 998 lỗi. Phương án luôn đoán dương sửa 257 ca và gây thêm 713 lỗi. Trên ReVeal, hai cặp số tương ứng là 201/116 và 114/1.843. Nếu biết trước để chọn dự đoán đúng mỗi khi ít nhất một trong hai mô hình đoán đúng, độ chính xác đạt 77,27% trên Devign và 93,36% trên ReVeal, so với 62,63% và 86,15% của H3-B.

Ở ngân sách truy vấn 10%, định tuyến theo lợi ích thay đổi BA so với định tuyến ngẫu nhiên +0,0195 [0,0129; 0,0262] trên Devign và −0,0487 [−0,0748; −0,0249] trên ReVeal. Chỉ ReVeal đáp ứng các tiêu chí H5.3 để loại trừ lợi ích của định tuyến. Phụ lục C trình bày các mức ngân sách khác.

### 4.6 Độ liên quan của ví dụ truy hồi và lỗi (RQ6)

Cả hai người chấm chọn ví dụ truy hồi B2 ở cả 30 ca thăm dò (15 ca mỗi bộ dữ liệu, Cohen’s κ = 1,00 trước phân xử). Mỗi ca ghép một ví dụ truy hồi B2 với một ví dụ ngẫu nhiên B2-rand từ lượt chạy seed 42. Người chấm thấy hàm mục tiêu và hai ví dụ ký hiệu A/B. Phiếu chấm không tiết lộ nhánh tạo ví dụ, nhãn bộ dữ liệu hay kết quả của mô hình. Ngoài lựa chọn cuối, người chấm ghi nhận thao tác đích (sink), biến, điều kiện kiểm tra (guard) và bằng chứng trong mã. Sau khi nhận đủ hai phiếu, điều phối viên mới đối chiếu bảng khóa A/B.

| Kết quả chấm thăm dò | Devign | ReVeal | Tổng |
|---|---:|---:|---:|
| Mục tiêu được cả hai người chấm | 15 | 15 | 30 |
| Đồng thuận về lựa chọn A/B cuối cùng | 15/15 | 15/15 | 30/30 |
| Cả hai chọn ví dụ B2 truy hồi | 15/15 | 15/15 | 30/30 |
| Ca cần phân xử | 0 | 0 | 0 |

Hai người cùng chọn A ở 15 ca và B ở 15 ca. Họ cũng đồng thuận ở cả tám cột rubric, nhưng cách chấm các cột này phần lớn đi theo lựa chọn cuối. Lý do thường gặp là hai đoạn mã cùng họ hàm, API hoặc mô-đun. Đợt thăm dò chỉ báo kết quả mô tả. Vì tất cả lựa chọn đều nhất trí, không có hai nhóm độ liên quan để ước lượng chênh lệch độ chính xác và khoảng tin cậy. Giai đoạn 2 sẽ đánh giá độ liên quan ở cấp cơ chế, độ chính xác theo nhóm và phân xử nhãn. Một phiếu đã có trên kho mã khi người còn lại chấm xong. Nhật ký của lượt nộp sau ghi rằng người chấm không mở phiếu có trước trong lúc chấm. Giả thuyết H6.1, rằng ví dụ liên quan giúp mô hình phát hiện lỗ hổng chính xác hơn, sẽ được kiểm tra ở giai đoạn sau.

### 4.7 Mở rộng thăm dò: học meta trên độ nhạy với prompt (LAVE so với PQVE)

Chúng tôi khảo sát liệu điểm của Qwen qua nhiều biến thể prompt có bổ sung thông tin cho mô hình nền hay không. PQVE dùng 34 đặc trưng có sẵn trước khi gọi LLM. LAVE bổ sung 10 điểm tổng hợp từ 14 lượt gọi cho mỗi hàm, ba tín hiệu liên quan đến B2 và 102 đặc trưng tương tác giữa ba tín hiệu đó với 34 đặc trưng nền. Mỗi mô hình dùng hồi quy logistic với mức phạt L2 được chọn trên ba fold validation có nhóm và ngưỡng MCC riêng chọn từ điểm validation ngoài fold. Kết quả chính của phân tích thăm dò này sử dụng mức phạt đồng đều giữa các đặc trưng (pen1) và SUP-LR huấn luyện trên kho ví dụ đã làm sạch với dung sai 10⁻⁴.

**Bảng E.** Chênh lệch giữa các mô hình và khoảng tin cậy 95%. MCC dùng ngưỡng riêng của từng mô hình, chọn trên validation. Bootstrap ghép cặp 5.000 lần theo commit trên Devign và theo tệp trên ReVeal. 149 là LAVE đầy đủ, 47 là LAVE bỏ các đặc trưng tương tác, 34 là PQVE.

| Dữ liệu | So sánh | ΔAUROC | ΔAP | ΔMCC |
|---|---|---:|---:|---:|
| Devign | 149 − 34 | +0,0230 [+0,0099 … +0,0367] | +0,0149 [-0,0027 … +0,0327] | +0,0613 [+0,0275 … +0,0941] |
| ReVeal | 149 − 34 | +0,0267 [+0,0066 … +0,0467] | +0,1295 [+0,0833 … +0,1713] | +0,0701 [+0,0227 … +0,1174] |
| Devign | 149 − 47 | +0,0083 [-0,0022 … +0,0186] | -0,0038 [-0,0192 … +0,0117] | +0,0136 [-0,0163 … +0,0428] |
| ReVeal | 149 − 47 | +0,0171 [-0,0034 … +0,0375] | +0,0794 [+0,0390 … +0,1142] | +0,0426 [-0,0008 … +0,0867] |
| Devign | 47 − 34 | +0,0147 [+0,0062 … +0,0230] | +0,0187 [+0,0086 … +0,0287] | +0,0477 [+0,0203 … +0,0741] |
| ReVeal | 47 − 34 | +0,0097 [-0,0018 … +0,0214] | +0,0501 [+0,0324 … +0,0692] | +0,0274 [-0,0061 … +0,0603] |

[Nguồn số liệu, LAVE/PQVE](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/evaluating/results/pen1/benchmark.json) · [149/47/34](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen1/benchmark.json).

AUROC của LAVE cao hơn PQVE 0,0230 trên Devign và 0,0267 trên ReVeal. MCC tăng tương ứng 0,0613 và 0,0701. Bốn khoảng tin cậy 95% đều nằm trên 0. Để khảo sát riêng các đặc trưng tương tác, chúng tôi so sánh mô hình đầy đủ 149 đặc trưng với phiên bản 47 đặc trưng. Ở pen1, AP trên ReVeal tăng 0,0794 (KTC 95% từ 0,0390 đến 0,1142). Các khoảng tin cậy còn lại của phép so 149 với 47 đều chứa 0. Khi tăng mức phạt tương đối của các đặc trưng tương tác lên 10 lần (pen10), AUROC của mô hình đầy đủ cao hơn bản 47 đặc trưng 0,0143 trên Devign (0,0073 đến 0,0215) và 0,0154 trên ReVeal (0,0062 đến 0,0244). Như vậy, lợi ích đo được của riêng các đặc trưng tương tác phụ thuộc cả chỉ số và mức phạt. Các tập test này từng được sử dụng khi phát triển phương pháp. Thực nghiệm mở rộng trên dữ liệu mới sẽ đánh giá phiên bản rút gọn với tám lượt gọi cho mỗi hàm.

## 5. Thảo luận

B2 dự đoán có lỗ hổng thường xuyên hơn B1 tại ngưỡng chung, dù các khoảng tin cậy ghép cặp của ΔAUROC đều chứa 0. Khi đảo nhãn ví dụ, các dự đoán cũng thay đổi dù mã mục tiêu và mã ví dụ giữ nguyên. Báo cáo AUROC cùng MCC hoặc F1 giúp phân biệt thay đổi về thứ hạng với thay đổi ở một ngưỡng cụ thể.

Người chấm ưu tiên các ví dụ truy hồi vì mã và chức năng tương đồng. Trên toàn bộ tập kiểm thử, khoảng tin cậy AUROC loại trừ mức cải thiện đã đặt ra so với ví dụ ngẫu nhiên. Một đợt chấm lớn hơn có nhãn về cơ chế gây lỗ hổng có thể kiểm tra liệu kiểu liên quan đó có cung cấp thêm thông tin so với sự tương đồng của mã.

SUP-LR là mốc để đánh giá bộ dự đoán chỉ dùng prompt. Phép so hai mô hình kết hợp ở ngưỡng chung kiểm tra điểm LLM có bổ sung thông tin sau khi mô hình đã dùng các đặc trưng nền hay không. Kết quả định tuyến cho thấy muốn gọi B2 có chọn lọc, cần nhận ra trước những trường hợp B2 có khả năng sửa đúng. Oracle ước lượng mức có thể đạt nếu biết trước các ca đó.

## 6. Các đe dọa đến tính hợp lệ

**Tính hợp lệ nội tại.** Nhóm đã xem kết quả kiểm thử trước khi đăng ký. Việc hiệu chỉnh hồi cứu B0/B1 làm đổi kết quả phụ thuộc ngưỡng, nhất là trên Devign. B2-rand trên ReVeal ở seed 42 và 43 gộp dữ liệu từ hai cấu hình môi trường chạy. Seed 44 lặp phép so với một cấu hình duy nhất. Trình dựng prompt cho lượt kiểm thử B1-full được sửa sau khi đã tiếp xúc tập kiểm thử. Lượt chạy đã sửa khớp với các prompt xác thực, nhưng quyết định chạy lại được đưa ra khi đã thấy kết quả kiểm thử, nên phép so ngân sách đồ thị chỉ ở mức mô tả.

**Tính hợp lệ của phép đo.** Nhãn ở cấp hàm có thể sai hoặc bỏ sót ngữ cảnh từ các hàm khác. Phép lọc trùng lặp xử lý các trường hợp chồng lặp với tập huấn luyện đã nhận diện được. Tỷ lệ dự đoán dương tại ngưỡng chung cho biết mô hình gán nhãn có lỗ hổng thường xuyên đến mức nào. Chấm thăm dò 30 ca chủ yếu phản ánh sự tương đồng về chức năng. Độ liên quan về cơ chế và nhiễu nhãn cần một đợt rà soát lớn hơn.

**Tính hợp lệ bên ngoài và thống kê.** Chúng tôi đánh giá một checkpoint trọng số mở đã lượng tử hóa, hai bộ dữ liệu và một ngân sách prompt. Nghiên cứu GPT-4 gốc dùng mẫu đánh giá khác. Phép so đồ thị trên ReVeal vẫn cho phép mức tăng AUROC đã định. Phụ lục D trình bày riêng các lượt API cũ vì cùng một prompt có thể cho kết quả khác nhau và nhà cung cấp từng trả phản hồi rỗng. Các kết quả B3, B1-H2 và chấm mù chỉ mô tả các cấu hình và mẫu thăm dò đã nêu.

## 7. Kết luận

Với Qwen3-Coder-30B-A3B-Instruct lượng tử hóa trên Devign và ReVeal, việc thêm đồ thị chương trình và ví dụ truy hồi vào prompt chỉ có mã nguồn không cải thiện xếp hạng tới biên 0,02 AUROC; khoảng tin cậy ghép cặp loại trừ mức tăng này trên cả hai tập kiểm thử. Cùng mô hình đó đổi khoảng một phần năm dự đoán trên Devign và một phần mười trên ReVeal khi chỉ đảo nhãn của ví dụ, và không đổi dự đoán nào khi chạy lặp prompt. Như vậy, prompt đầy đủ làm thay đổi quyết định theo nhãn của ví dụ mà không kèm mức tăng tương ứng về khả năng phân biệt. Kết luận về MCC trên Devign phụ thuộc vào bộ ngưỡng. Bộ phân loại có giám sát trên biểu diễn đóng băng vẫn vượt xa, và thêm điểm prompt vào mô hình meta có giám sát không đạt mức tăng 0,02 MCC tại ngưỡng chung. Các kết luận này chỉ áp dụng cho một checkpoint, một cách dựng prompt và hai bộ dữ liệu mà nhóm đã xem chỉ số kiểm thử B0–B2 trước khi đăng ký; mô hình, ngân sách prompt và bộ dữ liệu khác cần được kiểm tra riêng. Giao thức và artifact phân tích có tại [đăng ký OSF](https://osf.io/hpwyc/) (DOI 10.17605/OSF.IO/HPWYC) và [repo của dự án](https://github.com/kazunguyen/GRACE-summary).

## Tài liệu tham khảo

1. Lu, G., Ju, X., Chen, X., Pei, W., và Cai, Z. (2024). GRACE: Empowering LLM-based software vulnerability detection with graph structure and in-context learning. *Journal of Systems and Software*, 212, 112031. [DOI](https://doi.org/10.1016/j.jss.2024.112031)
2. Zhou, Y., Liu, S., Siow, J., Du, X., và Liu, Y. (2019). Devign: Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks. *NeurIPS*. [Bài báo](https://arxiv.org/abs/1909.03496)
3. Chakraborty, S., Krishna, R., Ding, Y., và Ray, B. (2022). Deep Learning Based Vulnerability Detection: Are We There Yet? *IEEE Transactions on Software Engineering*. [Bài báo](https://arxiv.org/abs/2009.07235)
4. Wang, Y., Wang, W., Joty, S., và Hoi, S. C. H. (2021). CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models for Code Understanding and Generation. *EMNLP*. [Bài báo](https://aclanthology.org/2021.emnlp-main.685/)
5. Min, S., và cộng sự. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? *EMNLP*. [Bài báo](https://aclanthology.org/2022.emnlp-main.759/)
6. Ding, Y., và cộng sự. (2024). Vulnerability Detection with Code Language Models: How Far Are We? [Bản thảo](https://arxiv.org/abs/2403.18624)
7. Kaniewski, S., Krämer, T., Bächle, J., Enzweiler, M., Menth, M., và Heer, T. (2026). Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection. [Bản thảo](https://arxiv.org/abs/2609.37669)
8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., và Ma, T. (2023). Larger language models do in-context learning differently. [Bản tiền in](https://arxiv.org/abs/2303.03846)

## Phụ lục A. Độ nhạy với mẫu trùng tập huấn luyện

Sau khi loại các mẫu trùng hoặc gần trùng với mã huấn luyện, ΔAUROC B2−B0 là −0,0204 [−0,0385; −0,0022] trên Devign và −0,0242 [−0,0593; 0,0105] trên ReVeal. Theo ngưỡng đăng ký, ΔMCC là +0,0179 [−0,0211; 0,0573] và −0,0273 [−0,0695; 0,0168]. Theo ngưỡng hồi cứu, các giá trị lần lượt là −0,0497 [−0,0940; −0,0049] và −0,0339 [−0,0737; 0,0068]. Sau khi lọc, cả hai khoảng tin cậy của ΔAUROC vẫn loại trừ mức tăng 0,02. Khoảng của ΔMCC trên Devign theo ngưỡng đăng ký vẫn cho phép mức tăng 0,03.

Trên Devign sau lọc trùng, cả KTC ΔAUROC và KTC ΔMCC hồi cứu đều nằm dưới 0, cho thấy B2 thấp hơn B0 theo hai chỉ số trong phân tích này.

## Phụ lục B. Bằng chứng đồ thị và ví dụ tương phản thăm dò

So với B1, B1-H2 cho ΔAUROC +0,031 [−0,004; 0,065] trên 934 hàm Devign có bằng chứng và +0,061 [−0,008; 0,127] trên 408 hàm ReVeal có bằng chứng. Trong nhóm thiếu bằng chứng, hai ước lượng lần lượt là +0,002 [−0,014; 0,019] và +0,002 [−0,020; 0,024]. Khoảng tin cậy của nhóm có bằng chứng khá rộng. Mỗi kết quả áp dụng cho nhóm tương ứng.

Cấu hình B3 thăm dò dùng một cặp ví dụ cố định cho mỗi bộ dữ liệu. So với B2 tại ngưỡng 0,5, tỷ lệ dự đoán dương thay đổi −1,10 và +17,02 điểm phần trăm trên Devign và ReVeal. Chênh lệch AUROC lần lượt là +0,0047 [−0,0135; 0,0228] và −0,0369 [−0,0650; −0,0079]. Các ước lượng này chỉ áp dụng cho những lượt chạy với cặp ví dụ cố định.

Sau phân tích đã đăng ký, nhóm chạy lại họ B3 với một cặp tương phản chọn riêng cho từng hàm đích (B3v2). Lượt chạy này là thăm dò, không thay B3 trong Bảng B hay trong bất kỳ phép so nào đã hiệu chỉnh Holm. Trên Devign, mỗi cặp nối một hàm train có lỗi với hàm không lỗi trùng với phiên bản đã vá của nó, dựng lại từ các commit sửa lỗi. ReVeal không có thông tin commit. Ở đó, mỗi hàm train có lỗi được ghép với hàm không lỗi mà bộ truy hồi GRACE xếp cao nhất, nên cặp ReVeal phản ánh độ tương đồng mã chứ không phải bản vá đã xác minh. Phần khác biệt chính do một script so token theo quy tắc viết ra. Hai người duyệt do AI mô phỏng đã lọc các cặp ứng viên; khâu này không phải duyệt bởi người và tách biệt với phần chấm mù ở Mục 4.6. Sau đó, bộ lọc độ dài giữ lại 84/219 cặp Devign và 201/1.522 cặp ReVeal. Với mỗi hàm đích, nhóm dùng cặp có độ tương đồng Jaccard token trung bình cao nhất, chọn không dựa vào nhãn. Ngưỡng validation được khóa trước các lượt chạy test, và ba trong bốn ngưỡng nằm ở biên lưới (Devign B3 0,03, B3-nodiff 0,01; ReVeal B3 0,99, B3-nodiff 0,72). So với B2, B3v2 làm AUROC thay đổi −0,0023 [−0,0201; 0,0151] trên Devign và +0,0274 [−0,0001; 0,0545] trên ReVeal. Tại các ngưỡng đã khóa, ΔMCC là −0,0546 [−0,0971; −0,0116] và +0,0207 [−0,0206; 0,0638]. Tỷ lệ dự đoán dương thay đổi +28,7 và −25,2 điểm phần trăm. Đảo nhãn cả hai ví dụ làm đổi 10,8% dự đoán trên Devign và 15,5% trên ReVeal so với B3v2. B3v2 không có lượt chạy lặp, nên các tỷ lệ này chưa trừ phần dao động giữa hai lần chạy. Trên ReVeal, 176 hàm test dùng chung tệp nguồn với cặp được chọn. [Chênh lệch B3v2](https://github.com/kazunguyen/grace-diagnosis-and-lave/blob/cff656de88ca7622030d79048988dc08d1081d7c/GRACE/B3v2/evidence/b3_deltas.json) · [nhật ký thay đổi ngày 04/12](https://github.com/kazunguyen/GRACE-summary/blob/docs/phase1-consolidation-20261125/CHANGES_AFTER_PREREG.md)

## Phụ lục C. Độ nhạy theo ngân sách

| Bộ dữ liệu | Ngân sách | Số truy vấn | BA khi định tuyến theo lợi ích | BA ngẫu nhiên (trung bình) | Số ca sửa đúng / gây thêm lỗi |
|---|---:|---:|---:|---:|---:|
| Devign | 5% | 137 | 0,6448 | 0,6336 | 34 / 15 |
| Devign | 10% | 274 | 0,6475 | 0,6280 | 54 / 26 |
| Devign | 25% | 683 | 0,6444 | 0,6109 | 127 / 96 |
| ReVeal | 5% | 114 | 0,6643 | 0,6943 | 47 / 24 |
| ReVeal | 10% | 228 | 0,6402 | 0,6888 | 68 / 41 |
| ReVeal | 25% | 569 | 0,6065 | 0,6651 | 85 / 93 |

*Mốc ngẫu nhiên là trung bình của 20 lượt chọn cùng ngân sách. Số ca sửa đúng và gây thêm lỗi được tính bằng cách so dự đoán sau định tuyến với dự đoán ban đầu của H3-B.*

### Đối chứng gán nhãn an toàn trên cùng các ID

Tại ngân sách 10% trên Devign, bộ phân loại nền không gọi LLM đạt balanced accuracy 0,6390. Dùng chính sách định tuyến đã học để chọn hàm và dùng B2 cho các hàm đã chọn đạt 0,6475. Nếu gán tất cả các hàm được chọn là an toàn, giữ dự đoán nền ở các hàm còn lại, balanced accuracy đạt 0,6418. Chênh lệch giữa hai cách xử lý trên cùng các hàm được chọn là 0,0057 (KTC 95% từ −0,0046 đến 0,0162). Trên ReVeal, ba số tương ứng là 0,7030, 0,6402 và 0,5823. B2 đạt kết quả cao hơn đối chứng gán an toàn trên các hàm được chọn (Δ = 0,0578, KTC 95% từ 0,0323 đến 0,0854), nhưng balanced accuracy toàn tập giảm so với khi chỉ dùng bộ phân loại nền. Đây là phân tích độ nhạy bổ sung. Đối chứng ngẫu nhiên trong bảng gốc chọn một tập hàm khác với cùng ngân sách và đo giá trị của chính sách chọn hàm.

| Tập | Ngân sách | Số ca | BA của gate | BA dùng B2 | BA dùng ALL-0 | ΔBA B2 trừ ALL-0 [KTC 95%] |
|---|---:|---:|---:|---:|---:|---:|
| Devign | 0% | 0 | 0,6390 | 0,6390 | 0,6390 | +0,0000 [+0,0000 … +0,0000] |
| Devign | 5% | 137 | 0,6390 | 0,6448 | 0,6413 | +0,0035 [-0,0035 … +0,0105] |
| Devign | 10% | 274 | 0,6390 | 0,6475 | 0,6418 | +0,0057 [-0,0046 … +0,0162] |
| Devign | 25% | 683 | 0,6390 | 0,6444 | 0,6292 | +0,0152 [-0,0005 … +0,0310] |
| ReVeal | 0% | 0 | 0,7030 | 0,7030 | 0,7030 | +0,0000 [+0,0000 … +0,0000] |
| ReVeal | 5% | 114 | 0,7030 | 0,6643 | 0,6394 | +0,0248 [+0,0058 … +0,0458] |
| ReVeal | 10% | 228 | 0,7030 | 0,6402 | 0,5823 | +0,0578 [+0,0323 … +0,0854] |
| ReVeal | 25% | 569 | 0,7030 | 0,6065 | 0,5325 | +0,0740 [+0,0451 … +0,1055] |


## Phụ lục D. Các lượt API lịch sử và dev-100

Trước khi tái lập với mô hình trọng số mở, nhóm đã thăm dò các biến thể GRACE qua API thương mại. Đợt kiểm toán tái tạo chỉ số của 36 lượt trên toàn bộ tập kiểm thử (18 lượt mỗi bộ dữ liệu, tổng cộng 90.108 cặp lượt chạy và hàm mục tiêu). Sai lệch tuyệt đối lớn nhất so với chỉ số đã lưu dưới 0,001. Bảng tóm tắt các lượt này cùng kết quả DeepSeek và dev-100 được ghi riêng trong đề cương. Các phân tích có trước đợt đánh giá hiện tại và được dùng làm bằng chứng thăm dò.

| Phân tích lịch sử | Devign | ReVeal |
|---|---|---|
| 36 lượt API, khoảng giá trị giữa các cấu hình (MCC kiểm thử) | 0,0510 đến 0,1079 | −0,0088 đến 0,0706 |
| Qwen3-Coder-480B trên Vertex, bản cơ sở → Full V1+V2 (MCC kiểm thử) | 0,0691 → 0,0721 | 0,0226 → 0,0505 |
| DeepSeek-V4.1-Flash, GRACE đầy đủ → H2-guarded (MCC kiểm thử) | 0,067 → 0,054 | 0,097 → 0,066 |
| Qwen3-Coder-480B, B2 → B3 trên dev-100 (MCC) | −0,030 → −0,110 | 0,145 → 0,189 |
| Độ nhạy nhãn ròng của B3 trên dev-100 | 18% | 13% |

Trên dev-100, tỷ lệ dự đoán dương của Devign tăng từ 29% lên 66% khi dùng cặp tương phản. Đề cương ghi KTC của ΔMCC chứa 0. Độ nhạy nhãn ròng của B2 là 31%, còn mức biến động khi chạy lặp là 4%. Kiểm toán API ghi nhận sáu nhãn dự đoán thay đổi giữa hai lượt gọi Vertex dù mã băm prompt giống nhau, và 9.206 phản hồi rỗng từ nhà cung cấp. [Bảng đủ 36 lượt](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/evidence/historical_api_36.csv) · [Kết quả lịch sử tại §2.1 và §2.3 của đề cương](https://github.com/kazunguyen/GRACE-summary/blob/main/docs/20261111/Option1-De_cuong_nghien_cuu_GRACE_hop_nhat.docx)

## Phụ lục E. Độ nhạy với mức phạt tương tác

**Bảng E-S.** Chênh lệch giữa các mô hình và khoảng tin cậy 95%. MCC dùng ngưỡng riêng của từng mô hình, chọn trên validation. Bootstrap ghép cặp 5.000 lần theo commit trên Devign và theo tệp trên ReVeal. 149 là LAVE đầy đủ, 47 là LAVE bỏ các đặc trưng tương tác, 34 là PQVE.

| Dữ liệu | So sánh | ΔAUROC | ΔAP | ΔMCC |
|---|---|---:|---:|---:|
| Devign | 149 − 34 | +0,0290 [+0,0182 … +0,0401] | +0,0292 [+0,0150 … +0,0434] | +0,0428 [+0,0106 … +0,0735] |
| ReVeal | 149 − 34 | +0,0251 [+0,0141 … +0,0361] | +0,1096 [+0,0772 … +0,1445] | +0,0396 [+0,0001 … +0,0783] |
| Devign | 149 − 47 | +0,0143 [+0,0073 … +0,0215] | +0,0104 [+0,0000 … +0,0210] | -0,0049 [-0,0322 … +0,0224] |
| ReVeal | 149 − 47 | +0,0154 [+0,0062 … +0,0244] | +0,0595 [+0,0363 … +0,0846] | +0,0122 [-0,0243 … +0,0489] |
| Devign | 47 − 34 | +0,0147 [+0,0062 … +0,0230] | +0,0187 [+0,0086 … +0,0287] | +0,0477 [+0,0203 … +0,0741] |
| ReVeal | 47 − 34 | +0,0097 [-0,0018 … +0,0214] | +0,0501 [+0,0324 … +0,0692] | +0,0274 [-0,0061 … +0,0603] |

[Nguồn số liệu, LAVE/PQVE](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/evaluating/results/pen10/benchmark.json) · [149/47/34](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen10/benchmark.json).

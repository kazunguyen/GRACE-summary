# Khi nào ví dụ truy hồi giúp xếp hạng lỗ hổng tốt hơn? Nghiên cứu tái lập có chẩn đoán GRACE

## Tóm tắt

Đồ thị chương trình và ví dụ truy hồi có thể làm thay đổi dự đoán của mô hình ngôn ngữ. Chúng tôi tái lập GRACE có đối chứng và đánh giá LAVE, bộ phân loại kết hợp điểm của mô hình ngôn ngữ với đặc trưng học có giám sát. Hai cấu hình Qwen và Gemma được đối chiếu trên cùng 2.732 hàm Devign và 2.274 hàm ReVeal. Một số kết quả Qwen đã được xem trước lần đăng ký đầu. Phân tích thăm dò cho thấy khi thêm ví dụ có nhãn vào đầu vào đã chứa đồ thị, mức thay đổi AUROC của Gemma cao hơn Qwen lần lượt 0,0332 (KTC 95% từ 0,0158 đến 0,0508) và 0,0549 (từ 0,0283 đến 0,0817). Hai cấu hình còn khác nhau về chỉ dẫn hệ thống và môi trường suy luận. Khi đảo nhãn ví dụ, hướng dịch điểm thường khác nhau ngay cả khi quyết định phân loại giữ nguyên. Trong phép kiểm đăng ký trước trên 553 cặp PrimeVul, chênh lệch MCC giữa LAVE tám lượt gọi và mô hình nền là −0,0047 (từ −0,0478 đến 0,0376). So với mô hình nền, LAVE phân loại đúng cả hai hàm ở nhiều cặp hơn nhưng xếp hàm có lỗ hổng trên bản vá ở ít cặp hơn. Chênh lệch này phụ thuộc vào việc bản vá dài hơn hay ngắn hơn hàm gốc. Thử nghiệm với Gemma cũng chưa xác nhận được lợi ích về MCC. Các kết quả cho thấy cần đánh giá riêng phản ứng với ví dụ, khả năng xếp hạng và giá trị bổ sung đối với phân loại.

**Từ khóa:** phát hiện lỗ hổng phần mềm, tái lập có chẩn đoán, đăng ký trước, học trong ngữ cảnh, đồ thị chương trình, PrimeVul, độ nhạy với prompt

## 1. Giới thiệu

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) phân loại từng hàm bằng cách đưa mã nguồn, đồ thị chương trình ở dạng văn bản và các ví dụ tương tự có nhãn vào mô hình ngôn ngữ. Lu và cộng sự báo cáo kết quả cải thiện với GPT-4 trên Devign (FFmpeg+Qemu), ReVeal và Big-Vul. Tuy vậy, một thành phần của prompt có thể làm đổi nhiều dự đoán mà không giúp điểm xếp các hàm có lỗ hổng lên cao hơn, chẳng hạn khi đẩy điểm qua ngưỡng theo cả hai chiều. Bài báo đặt hai câu hỏi nối tiếp nhau. Khi nào việc bổ sung ngữ cảnh vào prompt giúp xếp hạng tốt hơn? Và khi điểm của mô hình có thông tin, điểm đó có bổ sung gì cho một bộ phân loại đã khai thác mã nguồn hay không?

Chúng tôi bắt đầu từ prompt chỉ có mã nguồn, thêm đồ thị chương trình của hàm đích, rồi thêm một ví dụ truy hồi có nhãn. Các phép so riêng thay đổi đồ thị, mã ví dụ và nhãn ví dụ, và lượt chạy lặp cùng một prompt đo mức thay đổi giữa các lần chạy. Các prompt này được chấm bằng hai cấu hình mô hình trọng số mở trên cùng tập hàm, và điểm thu được được so với các bộ phân loại có giám sát học từ nhãn của bộ dữ liệu.

Bài báo có bốn đóng góp. Chúng tôi lần theo tác động của việc thêm đồ thị chương trình và ví dụ truy hồi trên cùng các hàm ở hai cấu hình. Chúng tôi tách thay đổi của điểm liên tục khỏi thay đổi của quyết định phân loại khi đảo nhãn. Chúng tôi đánh giá, trong một phần mở rộng đã đăng ký, việc kết hợp điểm prompt với đặc trưng có giám sát có đem lại giá trị phân loại bổ sung hay không. Cuối cùng, chúng tôi xem xét độ dài bản vá và các quyết định phụ thuộc ngưỡng ảnh hưởng thế nào đến cách đọc kết quả đánh giá theo cặp.

**Mức của từng kết quả.** Công trình gồm hai nghiên cứu đã đăng ký và các phân tích bổ sung sau đó. Mỗi kết quả được gắn một trong ba nhãn. Kết quả *đã đăng ký* là các phép so có quy tắc quyết định cố định trong một bản đăng ký: nghiên cứu đầu ([OSF hpwyc](https://osf.io/hpwyc/)), kèm lưu ý về tiếp xúc ở Mục 3.5, và phần mở rộng ([OSF 5fb7r](https://osf.io/5fb7r)), Mục 4.3 và 4.4. Kết quả *mô tả đã đăng ký* được nêu trong bản đăng ký là phân tích phụ hoặc phân tích độ nhạy, không có quy tắc quyết định. Kết quả *hậu kiểm* được xác định sau khi đã biết kết quả kiểm thử tương ứng; Mục 4.6 và Phụ lục B đến E là hậu kiểm. Với mỗi kết quả, chúng tôi cũng nêu phần dữ liệu kiểm thử nào đã được xem trước. Các quyết định kỹ thuật chốt sau khi đã xem dữ liệu kiểm thử, như tính lại ngưỡng, sửa bộ dựng prompt, sửa ví dụ truy hồi và fit lại mô hình, được liệt kê cùng hệ quả trong bảng ở Mục 3.5 và trong dòng thời gian ở Bảng 1.

## 2. Bối cảnh và công trình liên quan

Các bộ phát hiện dựa trên đồ thị như [Devign](https://arxiv.org/abs/1909.03496) và [ReVeal](https://arxiv.org/abs/2009.07235) học từ cấu trúc chương trình. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) thay vào đó đưa đồ thị dạng văn bản cho mô hình ngôn ngữ và truy hồi ví dụ theo độ tương tự. [Kaniewski và cộng sự](https://arxiv.org/abs/2609.37669) tái lập nhiều bộ phát hiện tăng cường truy hồi và chạy GRACE trên 5.480 cặp PrimeVul với các mô hình nền trọng số mở, chấm theo độ chính xác theo cặp và F1. [Stoltman và cộng sự](https://arxiv.org/abs/2606.25356) so sánh các cách biểu diễn chương trình trong prompt trên 107 trường hợp lấy từ PrimeVul và thấy prompt chỉ có đồ thị tốt hơn prompt gồm mã nguồn và đồ thị; họ dùng độ chính xác trên câu trả lời hợp lệ, còn chúng tôi thêm đồ thị vào mã nguồn như GRACE và đo AUROC trên toàn bộ điểm.

Các nghiên cứu về học trong ngữ cảnh đã hỏi nhãn của ví dụ có quan trọng hay không. [Min và cộng sự](https://aclanthology.org/2022.emnlp-main.759/) thấy nhãn ngẫu nhiên hầu như không làm đổi độ chính xác trên nhiều tác vụ phân loại, còn [Wei và cộng sự](https://arxiv.org/abs/2303.03846) thấy mô hình lớn hơn có thể làm theo nhãn bị đảo, ngược với tri thức sẵn có. Cả hai nghiên cứu không xét bài toán phát hiện lỗ hổng và đều đo thay đổi của quyết định. Chúng tôi chỉ đảo nhãn của ví dụ truy hồi, giữ nguyên mã ví dụ, và ghi lại cả hướng dịch của từng điểm lẫn việc quyết định có vượt ngưỡng đã khóa hay không, đặt cạnh lượt chạy lặp cùng một prompt.

Hai nghiên cứu liên quan đến cách chấm trên bộ dữ liệu theo cặp. [Cichoń và Dmitruk](https://arxiv.org/abs/2609.32890) chỉ ra điểm ở mức hàm phản ánh tần suất mô hình gắn cờ nhiều hơn là độ đúng ở mức cặp; vì vậy chúng tôi báo cáo tỷ lệ dự đoán dương và bốn trạng thái của cặp bên cạnh MCC. [Bian và cộng sự](https://arxiv.org/abs/2611.24489) báo cáo các bộ phát hiện trên PrimeVul thường chấm bản sửa cao hơn bản có lỗ hổng và quy chủ yếu cho độ dài hàm; vì vậy chúng tôi tách pair-rank theo chiều chênh lệch độ dài trong từng cặp. [Ding và cộng sự](https://arxiv.org/abs/2403.18624) ghi nhận nhiễu nhãn và trùng lặp giữa các tập chia, là lý do của bộ lọc trùng lặp.

Phần bổ sung của nghiên cứu này so với các hướng trên là thiết kế trên cùng tập hàm. Cùng các prompt, ví dụ truy hồi và hàm kiểm thử được chấm bởi hai cấu hình, để từng bước của prompt được so giữa hai cấu hình theo từng hàm, rồi điểm thu được được kiểm tra so với một bộ phân loại đã khai thác mã nguồn.

## 3. Phương pháp

### 3.1 Dữ liệu và cách chia tập

Chúng tôi dùng cách chia chính thức của Devign và ReVeal, coi có lỗ hổng là lớp dương. Tập kiểm định có 2.732 hàm Devign và 2.273 hàm ReVeal. Tập kiểm thử có 2.732 hàm Devign (1.255 hàm có lỗ hổng) và 2.274 hàm ReVeal (230 hàm có lỗ hổng).

Kho truy hồi được dựng từ dữ liệu huấn luyện. Chúng tôi loại các hàm trùng khớp với hàm ngoài tập huấn luyện, giữ một đại diện cho mỗi nhóm trùng lặp có nhãn nhất quán và bỏ các nhóm có nhãn mâu thuẫn. Kho sau làm sạch có 21.691 ví dụ Devign và 17.636 ví dụ ReVeal. Với phân tích trùng lặp (Phụ lục A), chúng tôi loại thêm các hàm kiểm thử trùng khớp với mã huấn luyện hoặc có độ tương tự Jaccard trên 3-gram token từ 0,90 trở lên, còn 2.472 hàm Devign và 1.978 hàm ReVeal. Dữ liệu PrimeVul của phần mở rộng được mô tả ở Mục 3.6.

### 3.2 Prompt, các nhánh và cấu hình mô hình

Prompt đặt mã hàm đích trước, sau đó là khối đồ thị và khối ví dụ, cuối cùng là chỗ cho câu trả lời nhị phân. Mã hàm đích giới hạn 3.000 token, hai khối còn lại mỗi khối 1.500 token, trong ngữ cảnh 8.192 token. Đồ thị được tuần tự hóa từ đồ thị thuộc tính mã của Joern; B1 lấy tối đa 40 nút và 80 cạnh đầu tiên. Khi truy hồi, chúng tôi dùng biểu diễn CodeT5 rồi xếp lại ứng viên theo độ tương tự từ vựng và cú pháp. Nhãn của ví dụ, nếu có, lấy từ kho huấn luyện. Nhãn của hàm đích không bao giờ có trong prompt.

| Nhánh | Thay đổi prompt hoặc đối chứng |
|---|---|
| B0 | Mã hàm đích và chỉ dẫn tác vụ (mốc zero-shot). |
| B1 | B0 thêm ngữ cảnh đồ thị. |
| B1-shuf | B1 với đồ thị của một hàm khác có số nút chênh không quá ±10%. |
| B1-full | Tuần tự hóa đồ thị lấp đầy ngân sách đồ thị (lịch sử bộ dựng ở Mục 3.5). |
| B2 | B1 thêm một ví dụ truy hồi và nhãn huấn luyện của nó. |
| B2-rand | B1 thêm một ví dụ chọn ngẫu nhiên (seed 42) và nhãn huấn luyện của nó. |
| B2-nolabel | B2 bỏ nhãn ví dụ. |
| B2-labelonly | B2 bỏ mã ví dụ, giữ nhãn. |
| B2-flip | B2 với nhãn ví dụ bị đảo. |
| B2-rep | Lặp lại B2 với cùng prompt, chạy thành một lượt suy luận riêng. |

![Các nhánh prompt và đối chứng](figures/protocol_vi.png)

*Sơ đồ giao thức. Chuỗi chính thêm một thành phần prompt ở mỗi bước.*

**Cấu hình Qwen.** Nghiên cứu đầu dùng Qwen3-Coder-30B-A3B-Instruct lượng tử hóa GGUF Q4_K_M, chạy bằng `llama-cpp-python` 0.3.16 với giải mã tham lam. Tại vị trí đầu ra đầu tiên, chúng tôi lấy logit `z₀` và `z₁` của hai token nhãn và tính `s = exp(z₁) / (exp(z₀) + exp(z₁))`. Định dạng phản hồi thô và tính hợp lệ của điểm được ghi riêng.

**Cấu hình Gemma.** Phần mở rộng chạy [Gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it) (GGUF Q4_K_M) trên bộ chấm llama.cpp gốc mới hơn, với chữ số 0 và 1 là token đơn, tắt chế độ suy nghĩ và có thêm một chỉ dẫn hệ thống. Ở mọi nhánh và mọi hàm kiểm thử, hai cấu hình nhận cùng nội dung người dùng: cùng văn bản prompt, cùng ví dụ truy hồi và cùng cách cắt, với mã băm trùng nhau. Vì vậy hai cấu hình khác nhau đồng thời ở trọng số mô hình, tokenizer và khuôn hội thoại, chỉ dẫn hệ thống và môi trường chạy, và chúng tôi không quy khác biệt giữa chúng cho riêng một yếu tố nào.

**Kiểm tra đầu vào.** Trước khi viết bản này, chúng tôi kiểm tra đầu vào của B2 và B2-flip trên toàn bộ 5.006 hàm kiểm thử. Ở mọi trường hợp, câu nhãn của B2 khớp với nhãn nguồn của ví dụ truy hồi trong kho huấn luyện, B2-flip mang nhãn bị đảo, còn mã ví dụ và phần còn lại của prompt giống hệt nhau giữa hai nhánh. Một mẫu phân tầng 138 hàm (50 hàm mỗi bộ chọn theo mã băm, cộng 38 hàm kiểm thử Devign có ví dụ bị thay trong lần hiệu chỉnh ở Mục 3.5) được đối chiếu thêm với mã băm của prompt đã chấm; mười dòng được đọc tay. Không phát hiện sai khác. Trong các nhãn ví dụ gốc, 1.468 ví dụ Devign và 2.029 ví dụ ReVeal mang nhãn không có lỗ hổng.

**Lượt chạy lặp.** B2-rep là một lượt suy luận riêng ở cả hai cấu hình. Với Qwen, lượt này chạy trong phiên riêng với nhãn cache riêng, và cả 5.006 bản ghi có thời điểm muộn hơn B2 với thời gian chạy dương. Với Gemma, lượt này chạy trong các phân đoạn riêng, mỗi phân đoạn có cơ sở dữ liệu kết quả, log và lần nạp mô hình riêng, với thời gian chạy tương đương B2; bộ chấm không có cache phản hồi, dù log không ghi từng yêu cầu. Các lượt lặp đã quan sát cho điểm trùng với B2 trên toàn bộ 10.012 bản ghi của hai cấu hình.

### 3.3 Mô hình có giám sát và mô hình meta LAVE

Mô hình SUP-LR đã đăng ký là hồi quy logistic trên embedding CodeT5 768 chiều đóng băng từ toàn bộ tập huấn luyện (dung sai bộ giải 10⁻⁴); bản fit lại trên kho truy hồi đã làm sạch với dung sai 10⁻⁸ được báo cáo bên cạnh (Mục 3.5). SUP-MLP dùng cùng embedding với một lớp ẩn rộng 128, còn SUP-METRIC là hồi quy logistic trên 26 chỉ số mã tĩnh. Mỗi mô hình chọn ngưỡng trên tập kiểm định. Chúng tôi báo cáo seed 42 và lưu seed 43, 44 trong artifact. ALL-0 và ALL-1 dự đoán cùng một lớp cho mọi hàm.

PQVE34 là hồi quy logistic trên 34 đặc trưng nền có sẵn trước khi truy vấn mô hình: tám đầu ra của các thành phần có giám sát và 26 chỉ số tĩnh. LAVE thêm điểm của prompt. Với ℓ(s) = log(s / (1 − s)) và điểm được kẹp trong [10⁻⁶, 1 − 10⁻⁶], LAVE thêm ba biến dẫn xuất từ B2: ℓ(s_B2), ℓ(s_B2) − ℓ(s_B2-flip) và ℓ(s_B2) − ℓ(s_B2-nolabel). Mô hình còn thêm 34 × 3 = 102 tích giữa các đặc trưng nền và ba biến này. Khối đặc trưng nền, khối điểm và khối biến dẫn xuất được chuẩn hóa riêng trên các dòng huấn luyện của từng lần fit (từng phần chia huấn luyện khi chọn mô hình, toàn bộ tập kiểm định với mô hình cuối); các tích được tạo từ giá trị đã chuẩn hóa rồi chuẩn hóa lại trên cùng các dòng đó.

Có hai bộ điểm. Cấu hình phát triển dùng 14 lượt gọi mỗi hàm và 10 cột điểm: tám nhánh một lượt (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel và B3) và trung bình của B1-shuf và B2-rand trên seed 42 đến 44. Cách này cho 47 cột trước và 149 cột sau khi thêm tương tác (LAVE149 và LAVE47). Cấu hình đã đăng ký dùng tám lượt gọi và tám cột điểm (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel và B2-rand seed 42), cho LAVE45 và LAVE147. Mỗi mô hình chọn hệ số phạt L2 C theo AP ngoài phần chia, ba phần chia theo nhóm trên tập kiểm định, từ lưới {0,001; 0,01; 0,05; 0,1; 1}, trong đó C = 0,001 là mức điều chuẩn mạnh nhất; sau đó chọn ngưỡng MCC trên điểm ngoài phần chia. Mức phạt chính đồng đều cho mọi hệ số; một thiết lập độ nhạy phạt các hệ số tương tác nặng gấp mười.

Ở nghiên cứu đầu, cặp mô hình meta P_pre và P_post dùng chung 34 đặc trưng nền và ba phần chia phân tầng theo nhóm; P_post thêm điểm B2, chỉ báo hợp lệ và tương tác với dự đoán nền. Cả hai dùng quyết định của P_pre khi điểm LLM không hợp lệ. Phân tích định tuyến đã đăng ký, trong đó một bộ phân loại quyết định trước khi truy vấn hàm nào được gửi tới mô hình, được tóm tắt ở Mục 4.5 và trình bày chi tiết ở Phụ lục C.

### 3.4 Chỉ số và suy luận thống kê

AUROC và độ chính xác trung bình (AP) được tính từ điểm liên tục; MCC, độ chính xác cân bằng, F1 và tỷ lệ dự đoán dương được báo cáo tại các ngưỡng đã nêu. Trên tập kiểm định, chúng tôi chọn ngưỡng có MCC cao nhất trên lưới từ 0,01 đến 0,99 bước 0,01, khi hòa thì ưu tiên gần 0,5. B2-flip và B2-rep dùng ngưỡng của B2. Khi so tỷ lệ dự đoán dương, mọi nhánh dùng ngưỡng 0,5.

Điểm được ghép theo ID kiểm thử, và KTC 95% dạng phân vị được tính bằng 5.000 lần bootstrap ghép cặp theo cụm (seed 20261117), lấy mẫu lại theo commit trên Devign (2.068 cụm kiểm thử) và PrimeVul, theo mã băm tệp nguồn trên ReVeal (646 cụm). Các biên đã đăng ký là 0,02 AUROC và 0,03 MCC cho phép so prompt, 0,15 MCC cho SUP-LR so với B2 và 0,02 MCC cho các phép so mô hình meta. Ở nghiên cứu đầu, kiểm định McNemar hai phía so lỗi phân loại ghép cặp tại ngưỡng của từng hàng MCC, và phương pháp Holm hiệu chỉnh 22 phép kiểm cho mỗi bộ ngưỡng: 11 phép so đã đăng ký trên mỗi bộ trong hai bộ dữ liệu.

**Hướng dịch khi đảo nhãn.** Gọi d là nhãn gốc của ví dụ truy hồi. Với mỗi hàm, hướng dịch là D = (1 − 2d)(s_flip − s_B2). D > 0 nghĩa là điểm dịch theo nhãn mới, D < 0 nghĩa là dịch ngược lại. Điểm có thể dịch mà quyết định phân loại tại ngưỡng vẫn giữ nguyên. Chúng tôi đếm mọi mức dịch, và đếm riêng các thay đổi quyết định tại ngưỡng B2 đã khóa.

### 3.5 Nghiên cứu đầu: đăng ký, tiếp xúc và sai lệch

Trước khi đăng ký, chúng tôi đã xem MCC và AUROC kiểm thử của B0, B1 và B2 trên cả hai bộ, cùng nhãn thô B2-flip của 230 hàm kiểm thử Devign, trong đó 225 hàm được giữ trong lượt chạy báo cáo. Lượt kiểm thử của mọi nhánh khác, các mô hình có giám sát, mô hình meta và phân tích định tuyến diễn ra sau khi đăng ký. Vì vậy các phép so giữa B0, B1 và B2 được coi là phân tích trên dữ liệu đã có, và mọi kết quả phụ thuộc ngưỡng được báo cáo theo cả ngưỡng đăng ký lẫn ngưỡng hồi cứu. [Đăng ký OSF](https://osf.io/hpwyc/) · [Hồ sơ tiếp xúc](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Hạng mục | Hệ quả khi diễn giải |
|---|---|
| Ngưỡng B0/B1 | Việc tính lại trên toàn bộ tập kiểm định diễn ra sau khi đã tiếp xúc dữ liệu kiểm thử. Chúng tôi giữ giá trị đã đăng ký và ghi các kết quả dùng giá trị mới là hồi cứu. |
| Bộ dựng B1-full | Sau khi tiếp xúc dữ liệu kiểm thử, chúng tôi sửa bộ dựng trên tập kiểm thử; bản sửa tái tạo đúng khối đồ thị của cả 5.005 prompt kiểm định dùng để chọn ngưỡng. Phép so vẫn chỉ mang tính mô tả. [Kiểm tra bộ dựng](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seed 42/43 | Mỗi lượt kết hợp hai hợp đồng môi trường chạy. Seed 44 dùng một hợp đồng và cho cùng kết luận ở biên AUROC. |
| Điểm B2 trong mô hình meta | Một lần hiệu chỉnh ví dụ làm đổi ví dụ truy hồi của 28 hàm kiểm định và 38 hàm kiểm thử Devign. Chúng tôi chạy lại phân tích mô hình meta và định tuyến với điểm B2 đã hiệu chỉnh; ước lượng Devign đổi ở chữ số thập phân thứ ba và không kết luận nào thay đổi. [Nhật ký thay đổi](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| Tập huấn luyện SUP-LR | Sau khi tiếp xúc dữ liệu kiểm thử, chúng tôi fit lại SUP-LR trên kho truy hồi đã làm sạch với dung sai 10⁻⁸ (ngưỡng Devign 0,36, ReVeal 0,15). MCC của SUP-LR − B2 đổi từ 0,1593 xuống 0,1534 trên Devign và từ 0,1939 xuống 0,1771 trên ReVeal; trong bốn tổ hợp tập huấn luyện và dung sai, chỉ kho đã làm sạch với dung sai 10⁻⁴ đưa ước lượng Devign xuống dưới biên 0,15 (0,1425). [Bản fit lại](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| Nguồn gốc môi trường chạy | Với các tiến trình kiểm thử B2-nolabel, B2-labelonly và B2-rep, bản ghi, mô hình, điểm và log tiến trình khớp nhau, nhưng bằng chứng về việc đặt lớp lên GPU chưa đầy đủ. [Kiểm tra môi trường](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |

Một gói tái tạo dựng lại Bảng 2 và 3, số đếm độ nhạy nhãn ở Mục 4.2 và phép so sau truy vấn ở Mục 4.5 từ điểm đã lưu; ngày 16/12/2026 gói này tái tạo đúng toàn bộ.

### 3.6 Phần mở rộng đã đăng ký: PrimeVul và cấu hình thứ hai

Sau các phân tích trên, chúng tôi đăng ký một nghiên cứu thứ hai trước khi chạy ([OSF 5fb7r](https://osf.io/5fb7r), DOI 10.17605/OSF.IO/5FB7R, công khai ngày 10/12/2026 lúc 11:30 UTC). Nghiên cứu gồm hai phần.

**E1 (PrimeVul, Qwen).** E1 hỏi mô hình meta có bổ sung thông tin trên dữ liệu không tham gia vào quá trình phát triển hay không. Chúng tôi dùng các hàm theo cặp của [PrimeVul](https://arxiv.org/abs/2403.18624): mỗi cặp gồm một hàm có lỗ hổng và phiên bản đã vá. Chúng tôi loại các cặp có hai hàm giống hệt nhau sau khi chuẩn hóa token, các cặp có hàm trùng với Devign hoặc ReVeal (trùng khớp hoặc Jaccard 3-gram token ≥ 0,90), và các cặp trùng với một cặp đánh giá trước đó. Tập kiểm thử còn 1.106 hàm trong 553 cặp thuộc 541 commit, tập kiểm định 1.102 hàm trong 551 cặp. Các thành phần có giám sát và kho truy hồi dùng tập huấn luyện PrimeVul đã làm sạch gồm 8.627 hàm. Qwen chấm tám prompt đã đăng ký cho mỗi hàm trên môi trường chạy ban đầu. Đại lượng chính là ΔMCC = MCC(LAVE147) − MCC(PQVE34) tại ngưỡng riêng của mỗi mô hình, với KTC 95% [L, U] và ước lượng điểm d. Thứ tự quyết định đã đăng ký là: U < 0, có hại; nếu không, U < 0,02, loại trừ mức tăng 0,02; nếu không, L > 0 và d ≥ 0,02, có lợi; còn lại là chưa đủ bằng chứng. AUROC, AP, pair-correct (cả hai hàm trong cặp được phân loại đúng), pair-rank (hàm có lỗ hổng được chấm cao hơn bản vá, hòa tính một nửa), các phép so 147 − 45 và 45 − 34, và hai tập con là phân tích mô tả đã đăng ký.

Joern không tạo được đồ thị dùng được cho 56 trong 1.106 hàm kiểm thử (48 lỗi do Joern báo, 8 đồ thị bị bộ lọc chất lượng loại); cả 56 prompt dùng nhánh thiếu đồ thị của bộ dựng, và Phụ lục F báo cáo tập con có đồ thị đầy đủ. Joern đánh số nút theo từng lô xử lý, nên mọi prompt PrimeVul dùng ID nút được đánh số lại trong từng hàm; một lần kiểm trên dữ liệu huấn luyện trước mọi lượt gọi mô hình xác nhận cách này làm prompt không phụ thuộc vị trí trong lô.

**E2 (Devign và ReVeal, Gemma).** E2 lặp lại ba phép chẩn đoán với cấu hình Gemma trên cùng các hàm kiểm thử Devign, ReVeal và cùng ví dụ truy hồi: (E2a) B2 so với B0, kiểm đồng thời ΔAUROC < 0,02 và ΔMCC < 0,03; (E2b) độ nhạy ròng, tức tỷ lệ đổi khi đảo nhãn trừ tỷ lệ đổi khi lặp tại ngưỡng B2 đã khóa, so với 0,15; và (E2c) LAVE147 so với PQVE34, fit lại trên điểm kiểm định của Gemma. Mỗi phép so có giá trị p một phía từ bootstrap theo cụm có tâm tại giả thuyết không, và phương pháp Holm hiệu chỉnh sáu giá trị p. Theo thiết kế, E1 dùng 17.664 lượt gọi mô hình và E2 dùng 85.094. Một lần kiểm trước khi chạy, phát lại 600 prompt kiểm định của Qwen trên môi trường của Gemma, cho tương quan Spearman 0,976 với điểm gốc và 95,3% trùng quyết định tại ngưỡng đã đăng ký, thấp hơn mức dự kiến 0,99 và 98%; vì vậy E1 giữ môi trường chạy Qwen ban đầu. Trước khi đăng ký, chúng tôi đã xem chỉ số từ các lượt chạy Gemma-4 trước đó trên cùng hàm kiểm thử qua API được lưu trữ với prompt GRACE gốc, nên E2 là một lần tái lập theo giao thức cố định chứ không phải phép kiểm trên dữ liệu chưa thấy.

**Bảng 1. Mốc thời gian của phần mở rộng đã đăng ký (UTC).** Mỗi bước liên kết với một commit, log chạy hoặc bản cập nhật OSF trong kho LAVE và trên OSF 5fb7r.

| Phần | Bước | Thời điểm | Bằng chứng |
|---|---|---|---|
| Cả hai | Công khai bản đăng ký | 10/12/2026, 11:30 | OSF 5fb7r |
| E1 | Commit trọng số và ngưỡng | 11/12, 02:22 | commit `db3fa13` |
| E1 | Bắt đầu chấm tập kiểm thử | 11/12, 02:41 | log chạy |
| E1 | Nộp thay đổi cách kiểm môi trường | 11/12, 03:23 | cập nhật OSF |
| E1 | Ghép nhãn kiểm thử | 11/12, 18:53 | log phân tích |
| E1 | Commit đồng thời mã băm điểm và bảng kết quả | 11/12, 18:54 | commit `05fc14f` |
| E2 | Commit ngưỡng Gemma, khóa E2a/E2b | 12/12, 04:58 | commit khóa |
| E2 | Bắt đầu chấm tập kiểm thử | 12/12, 04:59 | log chạy |
| E2 | Nộp thay đổi cách kiểm môi trường | 12/12, 08:02 | cập nhật OSF |
| E2 | Khóa lần đầu mô hình meta E2c, trước các lượt kiểm thử riêng của E2c | 12/12, 18:25 | commit khóa |
| E2 | Commit mã băm điểm kiểm thử, trước khi ghép nhãn | 13/12, 07:13 | commit |
| E2 | Nộp ghi chú về phiên trùng | 13/12, 07:16 | cập nhật OSF |
| E2 | Phát hiện lỗi đặc trưng nền của E2c sau các bảng E2 đầu tiên | 13/12, khoảng 14:30 | nhật ký |
| E2 | Commit kế hoạch sửa | 13/12, 15:20 | commit `777e062` |
| E2 | Commit bản fit E2c đã sửa | 13/12, 23:36 | commit `243fde2` |
| E2 | Nộp bản sửa thành phiên bản thứ sáu của hồ sơ đăng ký | 14/12, 00:42 (duyệt 01:57) | cập nhật OSF |

Trọng số và ngưỡng quyết định của E1 được commit trước khi chấm tập kiểm thử. Ngày 11/12, log phân tích ghi thời điểm ghép nhãn lúc 18:53 UTC. Mã băm điểm và kết quả được commit cùng lúc 18:54 UTC. Do đó chúng tôi không có một cam kết độc lập về điểm kiểm thử E1 trước khi ghép nhãn. Phần E1 của bản đăng ký yêu cầu kiểm thử mọi ID được giữ lại một lần sau khi các lựa chọn trên tập kiểm định đã khóa, và trình tự này đáp ứng yêu cầu đó; yêu cầu khóa tệp điểm trước khi ghép nhãn thuộc phần E2, và mã băm điểm của E2 được commit trước khi ghép nhãn. Thứ tự các bản ghi E1 không cho thấy điểm đã được cố định trước khi ghép nhãn, cũng không cho thấy nhãn đã được dùng khi chấm.

| Hạng mục (đăng ký 5fb7r) | Hệ quả khi diễn giải |
|---|---|
| Dấu vân tay môi trường, E1 và E2 | Dấu vân tay đã đăng ký gồm các mã băm thay đổi sau mỗi lần biên dịch. Vì vậy mỗi phần biên dịch phần chạy một lần rồi dùng lại, và mỗi phiên kiểm phần nhận dạng môi trường còn lại trước mọi lượt gọi mô hình. Cả hai thay đổi được nộp trước mọi kết quả kiểm thử. Prompt, kế hoạch, bộ chấm, mô hình, chỉ số và quy tắc quyết định không đổi. |
| Phiên đám mây, E2 | Năm phiên trùng, bị hủy khi còn trong hàng đợi bằng một cách không dừng được chúng, có thể đã chạy ngầm; đầu ra của chúng không bao giờ được tải về hay sử dụng. |
| Đặc trưng SUP, E2c | Mô hình meta E2c được khóa lần đầu trên đặc trưng nền có các cột SUP-LR lấy nhầm từ bản fit của nghiên cứu đầu (dung sai 10⁻⁴) thay vì bản fit đã đăng ký (kho đã làm sạch, dung sai 10⁻⁸). Sau khi phát hiện lỗi (Bảng 1), chúng tôi fit lại cả hai mô hình meta chỉ trên tập kiểm định với đặc trưng đã đăng ký; hệ số phạt và ngưỡng được chọn không đổi. Bản fit đã sửa diễn ra sau khi nhãn kiểm thử đã được ghép cho lượt chạy đầu, dù không dùng thông tin kiểm thử nào. ΔMCC Devign đổi từ +0,00938 thành +0,00937, giá trị ReVeal không đổi; không quyết định nào thay đổi. |
| Lượt kiểm thử E2c | E2c dùng lại điểm E2a/E2b cho các nhánh chung và có lượt kiểm thử riêng cho các nhánh còn lại. |
| Khóa kiểm định của E1 | Tìm kiếm theo nhóm chọn C = 0,001, mức điều chuẩn mạnh nhất trong lưới, cho cả ba mô hình E1; AP ngoài phần chia là 0,5715 cho PQVE34, 0,5653 cho LAVE45 và 0,5506 cho LAVE147, theo đúng thứ tự này ở mọi C. Với lưới rộng hơn, có thể đã chọn mức phạt mạnh hơn. |

## 4. Kết quả

### 4.1 Tái lập với Qwen (nghiên cứu đầu, đã đăng ký)

Prompt GRACE đầy đủ không xếp hạng hàm có lỗ hổng tốt hơn prompt chỉ có mã nguồn. ΔAUROC của B2 − B0 là −0,0100 [−0,0280; 0,0078] trên Devign và −0,0079 [−0,0357; 0,0183] trên ReVeal, và cả hai khoảng loại trừ mức tăng 0,02. Với ngưỡng đăng ký, khoảng MCC của Devign vẫn cho phép mức tăng 0,03, còn khoảng của ReVeal loại trừ; với ngưỡng hồi cứu, cả hai loại trừ. Chỉ số kiểm thử của B0 và B2 đã được xem trước khi đăng ký, nên đây là phân tích trên dữ liệu đã có. Thêm ví dụ làm tỷ lệ dự đoán dương tại ngưỡng chung 0,5 tăng từ 46,63% lên 65,08% trên Devign và từ 27,13% lên 46,00% trên ReVeal, trong khi khoảng ΔAUROC của B2 − B1 chứa 0.

**Bảng 2. Một số chỉ số kiểm thử, seed 42.** MCC theo bộ ngưỡng đăng ký và bộ ngưỡng hồi cứu, ngưỡng trong ngoặc; hai bộ chỉ khác nhau ở B0 và B1. Chỉ số kiểm thử của B0, B1 và B2 đã được xem trước khi đăng ký. F1 dùng ngưỡng chung 0,5. *Nguồn:* tệp xuất `table_A_metrics.csv` trong `tables_prereg/` và `tables_corrected/` tại commit bc4b745; bản fit lại trong `reproduction/donor_sup_tol1e8_20261207/anchor/sup_lr_table_a.json`.

| Nhánh | Devign AUROC | Devign AUPRC | MCC Devign theo ngưỡng đăng ký (τ) | MCC Devign theo ngưỡng hồi cứu (τ) | Devign F1 @ 0,5 | ReVeal AUROC | ReVeal AUPRC | MCC ReVeal theo ngưỡng đăng ký (τ) | MCC ReVeal theo ngưỡng hồi cứu (τ) | ReVeal F1 @ 0,5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL-1 | — | — | — | — | 0,6295 | — | — | — | — | 0,1837 |
| B0 | 0,5405 | 0,5153 | 0,0292 (0,08) | 0,0922 (0,98) | 0,5042 | 0,5740 | 0,1260 | 0,0856 (0,44) | 0,0874 (0,30) | 0,2019 |
| B1 | 0,5335 | 0,5023 | 0,0641 (0,88) | 0,0788 (0,98) | 0,4943 | 0,5841 | 0,1238 | 0,0532 (0,74) | 0,0523 (0,63) | 0,1795 |
| B2 | 0,5305 | 0,4856 | 0,0597 (0,70) | 0,0597 (0,70) | 0,5592 | 0,5662 | 0,1221 | 0,0645 (0,12) | 0,0645 (0,12) | 0,1959 |
| SUP-LR, fit đăng ký | 0,6559 | 0,6321 | 0,2190 (0,37) | 0,2190 (0,37) | 0,5434 | 0,7709 | 0,2841 | 0,2584 (0,15) | 0,2584 (0,15) | 0,2323 |
| SUP-LR, fit lại | 0,6566 | 0,6335 | 0,2131 (0,36) | 0,2131 (0,36) | 0,5414 | 0,7435 | 0,2657 | 0,2415 (0,15) | 0,2415 (0,15) | 0,2364 |

**Bảng 3. Các phép so ghép cặp đã đăng ký của nghiên cứu đầu.** Δ là nhánh thứ nhất trừ nhánh thứ hai, kèm KTC 95% từ bootstrap ghép cặp theo cụm và kết luận theo biên δ. Các hàng MCC ghi p McNemar hai phía và p hiệu chỉnh Holm trên 22 phép kiểm trong mỗi bộ ngưỡng. "Ngưỡng khóa" là ngưỡng kiểm định của từng nhánh, áp nguyên lên tập kiểm thử. *Nguồn:* [`contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) tại commit bc4b745 (phân vùng `full`, seed 42); các hàng fit lại từ `reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`.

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

Với Qwen, ví dụ ngẫu nhiên xếp hạng tốt ngang ví dụ truy hồi (khoảng B2 − B2-rand dưới 0,02 trên cả hai bộ; seed 44 trên ReVeal, với một hợp đồng môi trường, cho −0,0087 [−0,0304; 0,0142]), và bỏ nhãn ví dụ không làm đổi xếp hạng. B2-labelonly vượt B1 0,0128 và 0,0165 AUROC, đều dưới 0,02. Vì bản thân B2 − B1 âm (−0,0030 [−0,0186; 0,0122] và −0,0179 [−0,0400; 0,0041]), tiêu chí đã đăng ký yêu cầu B2-labelonly khôi phục 80% mức tăng từ B1 lên B2 không diễn giải được. Thêm đồ thị chỉ loại trừ mức tăng 0,02 trên Devign, và B1-full đạt AUROC 0,5311 và 0,5782 so với 0,5335 và 0,5841 của B1 (mô tả, Mục 3.5). B2 đạt F1 0,5592 trên Devign tại 0,5, thấp hơn mốc luôn dự đoán có lỗ hổng (0,6295); Lu và cộng sự báo cáo 0,6511 trên FFmpeg+Qemu và 0,4313 trên ReVeal với mô hình và mẫu khác.

![Đường ROC trên Devign](figures/fig_roc_devign.png)
![Đường ROC trên ReVeal](figures/fig_roc_reveal.png)

*Hình 1. Đường ROC của một số nhánh prompt và mô hình có giám sát trên từng tập kiểm thử chính thức. Đường chéo ứng với xếp hạng ngẫu nhiên.*

### 4.2 Độ nhạy nhãn với Qwen (nghiên cứu đầu, đã đăng ký)

Tại ngưỡng B2 đã khóa, đảo nhãn ví dụ làm đổi 554 trên 2.732 dự đoán Devign và 243 trên 2.274 dự đoán ReVeal, còn lặp lại B2 không làm đổi dự đoán nào trong 5.006 dự đoán. Độ nhạy ròng là 20,28 điểm phần trăm [18,75; 21,76] trên Devign và 10,69 [9,15; 12,25] trên ReVeal; khoảng của Devign nằm trên ngưỡng 15 điểm đã đăng ký, khoảng của ReVeal nằm dưới. Các số đếm này là thay đổi tại ngưỡng 0,70 (Devign) và 0,12 (ReVeal) lấy từ hồ sơ phân tích đã đăng ký (`sensitivity.csv`, chế độ `locked_B2`); bảng riêng của mã phân tích dùng ngưỡng chung 0,5 nên cho số đếm khác. Trong 2.732 dự đoán B2-flip trên Devign, 225 dự đoán đến từ một lượt chạy có nhãn thô đã được xem trước khi đăng ký.

### 4.3 Cấu hình thứ hai: Gemma trên Devign và ReVeal (E2, đã đăng ký)

Cả 85.094 lượt gọi Gemma đều trả về một chữ số với logit hữu hạn. Ngưỡng kiểm định là 0,03 (B0) và 0,97 (B2) trên Devign, 0,99 và 0,61 trên ReVeal; các mô hình meta fit lại dùng 0,45 (LAVE147) và 0,46 (PQVE34) trên Devign và 0,16 cho cả hai trên ReVeal.

**Quyết định đã đăng ký.** Bảng 4 liệt kê sáu phép so đã đăng ký. Không phép so nào đạt quy tắc quyết định, và mọi giá trị p sau hiệu chỉnh Holm bằng 1. Với E2a, giả thuyết được kiểm là đồng thời ΔAUROC < 0,02 và ΔMCC < 0,03; p Holm bằng 1 nghĩa là giả thuyết không có mức tăng đáng kể này không được ủng hộ, và điều đó phù hợp với việc AUROC tăng. Với E2b, độ nhạy ròng nằm trên 0 nhưng dưới ngưỡng 15 điểm đã đăng ký. Với E2c, cả hai khoảng đều chứa 0 và 0,02.

**Bảng 4. Các phép so E2 đã đăng ký.** E2a gộp hai giá trị p một phía bằng giá trị lớn hơn, nên hai hàng dùng chung một giá trị p. Đổi ròng đảo nhãn − lặp tính bằng điểm phần trăm. Holm hiệu chỉnh sáu phép so. *Nguồn:* [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/7a6e541/docs/osf/e2_test_results_20261213/table_E2.csv) cho E2a và E2b; [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/table_E2.csv) của bản fit đã sửa cho E2c.

| Bộ dữ liệu | Phép so | Đại lượng | Ước lượng [KTC 95%] | p thô | p Holm | Đạt quy tắc |
|---|---|---|---:|---:|---:|---|
| Devign | E2a | ΔAUROC (B2 − B0) | +0,0226 [+0,0101; +0,0349] | 0,674 | 1,000 | Không |
| Devign | E2a | ΔMCC (B2 − B0) | +0,0199 [−0,0100; +0,0502] | 0,674 | 1,000 | Không |
| Devign | E2b | Đổi ròng đảo nhãn − lặp, điểm % | 9,22 [8,06; 10,43] | 1,000 | 1,000 | Không |
| Devign | E2c | ΔMCC (LAVE147 − PQVE34) | +0,0094 [−0,0163; +0,0347] | 0,226 | 1,000 | Không |
| ReVeal | E2a | ΔAUROC (B2 − B0) | +0,0487 [+0,0245; +0,0728] | 0,991 | 1,000 | Không |
| ReVeal | E2a | ΔMCC (B2 − B0) | +0,0095 [−0,0269; +0,0471] | 0,991 | 1,000 | Không |
| ReVeal | E2b | Đổi ròng đảo nhãn − lặp, điểm % | 12,53 [10,86; 14,23] | 0,999 | 1,000 | Không |
| ReVeal | E2c | ΔMCC (LAVE147 − PQVE34) | −0,0122 [−0,0511; +0,0268] | 0,745 | 1,000 | Không |

**Ước lượng mô tả.** Khác với Qwen, Gemma xếp hạng hàm có lỗ hổng tốt hơn với prompt đầy đủ so với prompt chỉ có mã nguồn: ΔAUROC là +0,0226 [0,0101; 0,0349] trên Devign và +0,0487 [0,0245; 0,0728] trên ReVeal, và khoảng của ReVeal nằm hoàn toàn trên 0,02. Các khoảng ΔMCC chứa 0. Chỉ đảo nhãn ví dụ làm đổi 9,22% dự đoán Devign và 12,53% dự đoán ReVeal, còn prompt lặp không làm đổi dự đoán nào. Với nhãn bị đảo, AUROC giảm xuống 0,5447 và 0,5393. Giá trị E2c lấy từ bản fit đã sửa (Mục 3.6); lượt đầu cho +0,0094 [−0,0163; 0,0349] trên Devign và cùng giá trị ReVeal. Chênh lệch AUROC của E2c là −0,0035 [−0,0120; 0,0051] và +0,0110 [−0,0066; 0,0321]. Bảng 5 cho AUROC từng nhánh, không thuộc họ phép kiểm đã đăng ký.

**Bảng 5. Chỉ số kiểm thử mô tả của Gemma.** Phân vị bootstrap theo cụm 95% (5.000 lần lấy mẫu), không hiệu chỉnh. B2-rep tái tạo đúng B2. *Nguồn:* [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/c33414c/docs/osf/e2_test_results_20261213/descriptive/e2_descriptive_test.csv) cho các nhánh prompt; [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/e2_descriptive_test.csv) của bản fit đã sửa cho mô hình meta.

| Đại lượng | Devign | ReVeal |
|---|---:|---:|
| AUROC B0 | 0,5670 [0,5409; 0,5937] | 0,5585 [0,5052; 0,6129] |
| AUROC B1 | 0,5593 [0,5331; 0,5860] | 0,5702 [0,5198; 0,6208] |
| AUROC B1-full | 0,5561 [0,5296; 0,5825] | 0,5735 [0,5237; 0,6242] |
| AUROC B2 | 0,5896 [0,5657; 0,6147] | 0,6071 [0,5587; 0,6561] |
| AUROC B2-flip | 0,5447 [0,5188; 0,5709] | 0,5393 [0,4866; 0,5924] |
| AUROC B2-rep | 0,5896 [0,5657; 0,6147] | 0,6071 [0,5587; 0,6561] |
| AUROC B2-labelonly | 0,5710 [0,5450; 0,5971] | 0,5819 [0,5327; 0,6328] |
| AUROC B2-nolabel | 0,5650 [0,5391; 0,5914] | 0,5912 [0,5415; 0,6418] |
| AUROC B2-rand | 0,5593 [0,5332; 0,5855] | 0,5706 [0,5208; 0,6214] |
| AUROC PQVE34 | 0,7123 [0,6865; 0,7380] | 0,7839 [0,7372; 0,8263] |
| AUROC LAVE147 | 0,7089 [0,6823; 0,7352] | 0,7949 [0,7512; 0,8345] |
| MCC PQVE34 | 0,2820 [0,2390; 0,3242] | 0,3368 [0,2740; 0,3974] |
| MCC LAVE147 | 0,2913 [0,2468; 0,3355] | 0,3245 [0,2578; 0,3873] |

### 4.4 PrimeVul với Qwen (E1, đã đăng ký)

Cả 8.848 lượt gọi kiểm thử đều trả về điểm hữu hạn. Tập kiểm định chọn C = 0,001 cho cả ba mô hình và ngưỡng 0,53 (PQVE34), 0,49 (LAVE45) và 0,48 (LAVE147).

LAVE147 đạt MCC 0,0755 và PQVE34 đạt 0,0802, chênh lệch −0,0047 [−0,0478; 0,0376]. Khoảng này chứa 0 và vượt quá 0,02, nên quy tắc đã đăng ký xếp kết quả vào loại chưa đủ bằng chứng: dữ liệu không cho thấy mức tăng 0,02 đã định, cũng không loại trừ được nó, và còn cho phép một mức giảm cỡ tương đương. Nửa độ rộng của khoảng, 0,0427, lớn hơn hai lần biên. Chúng tôi không kết luận hai mô hình tương đương. Cả ba mô hình chỉ xếp hạng tốt hơn ngẫu nhiên một chút (AUROC từ 0,560 đến 0,574). Thêm tám điểm vào PQVE34 (LAVE45 − PQVE34) làm AUROC tăng 0,0096 [0,0035; 0,0156] và AP tăng 0,0086 [0,0022; 0,0146], là ước lượng mô tả đã đăng ký, không kèm thay đổi MCC rõ ràng. Thêm 102 tương tác (147 − 45) không tạo chênh lệch MCC, AUROC hay AP nào có khoảng loại trừ 0.

Ở mức cặp, LAVE147 phân loại đúng cả hai hàm ở 11,0% số cặp so với 6,1% của PQVE34 (+4,9 điểm [1,6; 8,1]), nhưng chấm hàm có lỗ hổng cao hơn bản vá ở 64,6% số cặp so với 73,2% (−8,6 điểm [−13,3; −4,2]). Chênh lệch xếp hạng này tập trung ở 455 cặp có bản vá dài hơn hàm có lỗ hổng (−0,114 [−0,164; −0,064]); khi hai chiều độ dài có trọng số bằng nhau, chênh lệch là −0,0117 [−0,0796; 0,0553] (Mục 4.6). Pair-correct phụ thuộc vào số hàm mà mô hình gắn cờ: PQVE34 dự đoán 15,4% hàm kiểm thử có lỗ hổng, LAVE147 67,9%. Tập con có đồ thị đầy đủ cho ΔMCC −0,0041 [−0,0479; 0,0399], tập con không có hàm gần trùng mã huấn luyện cho −0,0205 [−0,0638; 0,0222] (Phụ lục F). Hai phân tích độ nhạy đã đăng ký cũng giữ 0 và 0,02 trong khoảng MCC: phạt tương tác gấp mười cho +0,0254 [−0,0135; 0,0637], còn áp ngưỡng của PQVE34 cho mọi mô hình cho +0,0113 [−0,0296; 0,0528] ([nguồn](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/0c71f82/docs/osf/e1_sensitivity_20261213/e1_sensitivity_metrics.csv)).

**Bảng 6. E1 trên tập kiểm thử PrimeVul (1.106 hàm, 553 cặp, 541 commit).** Mỗi mô hình dùng ngưỡng kiểm định riêng cho MCC và pair-correct; pair-rank tính hòa là một nửa. Chỉ hàng MCC của LAVE147 − PQVE34 là kết quả chính đã đăng ký; các khoảng khác là mô tả. *Nguồn:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), quần thể `all`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0802 [0,0532; 0,1092] | 0,5596 [0,5497; 0,5709] | 0,5588 [0,5485; 0,5741] | 0,0615 [0,0417; 0,0826] | 0,7315 [0,6956; 0,7676] |
| LAVE45 | 0,0961 [0,0692; 0,1257] | 0,5692 [0,5578; 0,5822] | 0,5675 [0,5549; 0,5844] | 0,1067 [0,0820; 0,1341] | 0,6926 [0,6545; 0,7315] |
| LAVE147 | 0,0755 [0,0417; 0,1093] | 0,5741 [0,5565; 0,5920] | 0,5640 [0,5464; 0,5872] | 0,1103 [0,0848; 0,1369] | 0,6456 [0,6047; 0,6853] |
| LAVE147 − PQVE34 | −0,0047 [−0,0478; +0,0376] | +0,0145 [−0,0013; +0,0295] | +0,0052 [−0,0137; +0,0246] | +0,0488 [+0,0164; +0,0806] | −0,0859 [−0,1325; −0,0415] |
| LAVE147 − LAVE45 | −0,0206 [−0,0579; +0,0169] | +0,0049 [−0,0093; +0,0185] | −0,0035 [−0,0210; +0,0158] | +0,0036 [−0,0251; +0,0325] | −0,0470 [−0,0909; −0,0036] |
| LAVE45 − PQVE34 | +0,0159 [−0,0235; +0,0553] | +0,0096 [+0,0035; +0,0156] | +0,0086 [+0,0022; +0,0146] | +0,0452 [+0,0127; +0,0785] | −0,0389 [−0,0744; −0,0036] |

**Liên hệ với kết quả phát triển.** Trên tập kiểm thử Devign và ReVeal đã dùng khi phát triển, LAVE149 với 14 lượt gọi từng vượt PQVE34 +0,0613 [0,0275; 0,0941] và +0,0701 [0,0227; 0,1174] MCC (hậu kiểm, Phụ lục E). Trên hai bộ dữ liệu phát triển, biến thể Qwen tám lượt vẫn giữ lợi thế MCC so với PQVE34 (+0,0612 [0,0278; 0,0942] và +0,0696 [0,0196; 0,1170]), với ΔMCC (14 − 8 lượt) là −0,0013 [−0,0120; 0,0084] và +0,0041 [0,0000; 0,0092] ([nguồn](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/bridge_14v8_20261213/exact_frozen8/bridge_14v8_test.csv)). Kết quả này chưa cho biết tác động của việc giảm số lượt gọi có khác đi trên PrimeVul hay với Gemma hay không. Qua các phép kiểm đã đăng ký (E1 trên PrimeVul với Qwen, E2c trên Devign và ReVeal với Gemma), lợi ích MCC của LAVE chưa được xác nhận.

### 4.5 Mô hình có giám sát và giá trị sau truy vấn (nghiên cứu đầu, đã đăng ký)

SUP-LR vượt B2 0,1593 MCC [0,0952; 0,2267] trên Devign và 0,1939 [0,1136; 0,2714] trên ReVeal với bản fit đã đăng ký, và 0,1534 [0,0891; 0,2206] và 0,1771 [0,1048; 0,2493] sau khi fit lại. Các ước lượng nằm sát biên 0,15: qua bốn bản fit SUP-LR trong gói tái tạo, ước lượng Devign dao động từ 0,1425 đến 0,1593. SUP-LR đạt AUROC 0,6559 và 0,7709 (bản fit đã đăng ký), nên chỉ ReVeal đạt tiêu chí AUROC riêng 0,68.

Thêm điểm B2 vào mô hình meta có giám sát không đạt mức tăng MCC 0,02 tại ngưỡng chung. Với ngưỡng chọn trên dự đoán kiểm định của P_pre (0,53 và 0,20), ΔMCC của P_post − P_pre là −0,0016 [−0,0107; 0,0075] trên Devign và −0,0078 [−0,0169; −0,0010] trên ReVeal, còn ΔAUROC là −0,0015 [−0,0040; 0,0012] và −0,0004 [−0,0017; 0,0009]. Với ngưỡng riêng, khoảng của ReVeal lên tới 0,0260 và vẫn cho phép mức tăng 0,02.

So với quyết định mặc định có giám sát, B2 sửa đúng 400 lỗi Devign và 164 lỗi ReVeal nhưng gây thêm 716 và 875 lỗi; không số sửa đúng nào vượt phân vị 95 đã đăng ký của một chuyên gia ngẫu nhiên có cùng tỷ lệ dương (464,0 và 173,3). Ở ngân sách truy vấn 10%, bộ định tuyến được huấn luyện để dự đoán chỗ mô hình giúp ích làm đổi độ chính xác cân bằng so với định tuyến ngẫu nhiên +0,0195 [0,0129; 0,0262] trên Devign và −0,0487 [−0,0748; −0,0249] trên ReVeal; chỉ ReVeal đạt tiêu chí đã đăng ký để loại trừ lợi ích định tuyến (Phụ lục C). Trong lượt đánh giá mù thử nghiệm 30 trường hợp, cả hai người chấm đều chọn ví dụ truy hồi thay vì ví dụ ngẫu nhiên ở mọi trường hợp (Cohen's κ = 1,00), chủ yếu dựa vào họ hàm, API hoặc mô-đun chung; mức liên quan về cơ chế để dành cho một đợt đánh giá lớn hơn.

### 4.6 Phân tích hậu kiểm: hai cấu hình khác nhau ở đâu

Các phân tích ở mục này được xác định trong một tệp quy tắc commit trước khi mỗi phân tích đọc nhãn kiểm thử, nhưng sau khi đã biết kết quả đăng ký của E1 và E2. Bảng 7 đến 10 kết hợp các phân tích ngày 14/12/2026 với các phân tích bổ sung chạy ngày 16/12/2026. Đây là kết quả hậu kiểm và mô tả, không thay đổi ước lượng, khoảng tin cậy hay quyết định đã đăng ký nào. Các khoảng là phân vị bootstrap theo cụm 95% (5.000 lần lấy mẫu, seed 20261117), không hiệu chỉnh cho nhiều phép so. Mọi chênh lệch Gemma − Qwen gộp cả mô hình, chỉ dẫn hệ thống và môi trường chạy (Mục 3.2).

**Bước nào của prompt làm đổi xếp hạng.** Bảng 7 tách chênh lệch của prompt đầy đủ thành bước thêm đồ thị và bước thêm ví dụ cho cả hai cấu hình, trên cùng các hàm với cùng nội dung người dùng. Hai cấu hình khác nhau ở bước thêm ví dụ, không khác ở bước thêm đồ thị. Trong cấu hình Gemma, thêm ví dụ làm AUROC tăng 0,0302 và 0,0370, còn với Qwen AUROC thay đổi −0,0030 và −0,0179. So trực tiếp hai bước, tức chênh lệch ở bước ví dụ trừ chênh lệch ở bước đồ thị, cho +0,0339 [0,0107; 0,0580] trên Devign và +0,0533 [0,0178; 0,0880] trên ReVeal.

**Bảng 7. ΔAUROC theo bước prompt trên tập kiểm thử Devign và ReVeal.** Hàng cuối của mỗi bộ so hai bước trên cùng các lần lấy mẫu bootstrap. *Nguồn:* `docs/osf/cpu_analyses_20261214/` (bước 2) và phân tích ngày 16/12 (bảng 05).

| Bộ dữ liệu | Bước | Qwen | Gemma | Gemma − Qwen |
|---|---|---:|---:|---:|
| Devign | Đồ thị (B1 − B0) | −0,0070 [−0,0197; 0,0057] | −0,0076 [−0,0159; 0,0005] | −0,0006 [−0,0149; 0,0137] |
| Devign | Ví dụ (B2 − B1) | −0,0030 [−0,0186; 0,0122] | +0,0302 [0,0210; 0,0399] | +0,0332 [0,0158; 0,0508] |
| Devign | Toàn bộ (B2 − B0) | −0,0100 [−0,0280; 0,0078] | +0,0226 [0,0101; 0,0349] | +0,0326 [0,0115; 0,0535] |
| Devign | Bước ví dụ − bước đồ thị | — | — | +0,0339 [0,0107; 0,0580] |
| ReVeal | Đồ thị (B1 − B0) | +0,0101 [−0,0092; 0,0287] | +0,0117 [−0,0035; 0,0264] | +0,0016 [−0,0171; 0,0201] |
| ReVeal | Ví dụ (B2 − B1) | −0,0179 [−0,0400; 0,0041] | +0,0370 [0,0186; 0,0560] | +0,0549 [0,0283; 0,0817] |
| ReVeal | Toàn bộ (B2 − B0) | −0,0079 [−0,0357; 0,0183] | +0,0487 [0,0245; 0,0728] | +0,0565 [0,0265; 0,0877] |
| ReVeal | Bước ví dụ − bước đồ thị | — | — | +0,0533 [0,0178; 0,0880] |

**Phần nào của ví dụ có tác dụng.** Bảng 8 báo cáo, với từng đối chứng ví dụ, chênh lệch Gemma − Qwen của AUROC giữa B2 và đối chứng; cả bốn đối chứng đều được báo cáo. Trong cấu hình Gemma, B2 vượt B2-rand 0,0303 [0,0205; 0,0406] và 0,0365 [0,0184; 0,0554], vượt B2-labelonly 0,0185 và 0,0253, và vượt B2-nolabel 0,0246 và 0,0159 (cận dưới ReVeal 0,0013). Trong cấu hình Qwen, chỉ B2 − B2-labelonly trên ReVeal loại trừ 0, và giá trị này âm (−0,0344 [−0,0588; −0,0103]). B2 − B2-flip là 0,0065 [−0,0105; 0,0233] và 0,0401 [0,0155; 0,0648] với Qwen, 0,0449 [0,0330; 0,0571] và 0,0679 [0,0416; 0,0935] với Gemma. Nhãn của ví dụ truy hồi, dùng trực tiếp làm điểm mà không gọi mô hình, đạt AUROC 0,5482 [0,5255; 0,5713] trên Devign, 0,5465 [0,5157; 0,5787] trên ReVeal và 0,5416 trên PrimeVul. Đối chứng nhãn này khác với B2-labelonly, vốn là điểm do mô hình trả về (Qwen 0,5462, 0,6005 và 0,5300; Gemma 0,5710 và 0,5819).

**Bảng 8. Chênh lệch Gemma − Qwen của AUROC(B2) − AUROC(đối chứng).** Cùng các lần lấy mẫu bootstrap cho hai cấu hình; B2-rand dùng seed 42 ở cả hai.

| Đối chứng | Devign [KTC 95%] | ReVeal [KTC 95%] |
|---|---:|---:|
| B2-rand | +0,0316 [0,0132; 0,0498] | +0,0508 [0,0261; 0,0763] |
| B2-labelonly | +0,0343 [0,0164; 0,0526] | +0,0597 [0,0337; 0,0863] |
| B2-nolabel | +0,0210 [0,0067; 0,0364] | +0,0219 [−0,0011; 0,0459] |
| B2-flip | +0,0384 [0,0154; 0,0626] | +0,0278 [−0,0133; 0,0678] |

**Hướng dịch điểm và hướng đổi quyết định khi đảo nhãn.** Bảng 9 đếm, cho từng cấu hình, số hàm có điểm dịch theo nhãn mới (D > 0, Mục 3.4), tách theo chiều đảo nhãn, và bên cạnh là số quyết định đổi tại ngưỡng đã khóa. Không có trường hợp dịch đúng bằng 0. Với Qwen, phần lớn điểm dịch ngược nhãn mới; với Gemma, phần lớn dịch theo nhãn mới. Vì ReVeal có 2.029 ví dụ mang nhãn 0 và 245 mang nhãn 1, tỷ lệ gộp bị chi phối bởi các lần đảo từ 0 sang 1; cột trọng số bằng nhau lấy trung bình hai chiều đảo. Chênh lệch Gemma − Qwen về tỷ lệ dịch theo nhãn mới là 0,5743 [0,5532; 0,5954] trên Devign và 0,4714 [0,4400; 0,5043] trên ReVeal (trọng số bằng nhau: 0,5279 [0,4895; 0,5676]). PrimeVul không có ngưỡng khóa cho các nhánh prompt và không có lượt lặp, nên hàng này chỉ là mô tả tại 0,5.

**Bảng 9. Đảo nhãn: hướng dịch điểm và thay đổi quyết định.** Thay đổi quyết định dùng ngưỡng B2 đã khóa (PrimeVul: 0,5). *Nguồn:* bảng 07 và 11 của phân tích ngày 16/12; số quyết định từ `cpu_analyses_20261214/`.

| Bộ dữ liệu | Cấu hình | Điểm dịch theo nhãn mới | Đảo 0 → 1 | Đảo 1 → 0 | Trọng số bằng nhau | Số quyết định đổi | Theo / ngược nhãn mới |
|---|---|---:|---:|---:|---:|---:|---:|
| Devign | Qwen | 521 / 2.732 (19,1%) | 20,8% | 17,1% | 18,9% | 554 | 40 / 514 |
| ReVeal | Qwen | 932 / 2.274 (41,0%) | 43,1% | 23,3% | 33,2% | 243 | 56 / 187 |
| PrimeVul | Qwen | 163 / 1.106 (14,7%) | 15,3% | 14,1% | 14,7% | 174 | 7 / 167 |
| Devign | Gemma | 2.090 / 2.732 (76,5%) | 78,3% | 74,4% | 76,4% | 252 | 160 / 92 |
| ReVeal | Gemma | 2.004 / 2.274 (88,1%) | 88,7% | 83,3% | 86,0% | 285 | 259 / 26 |

Độ lớn của mức dịch cũng khác nhau. Với Gemma, 90,74% (Devign) và 93,32% (ReVeal) điểm B2 nằm ngoài đoạn [0,05; 0,95], và 65,41% và 62,80% lần đảo làm điểm thay đổi dưới 0,001; trên thang log-odds, vốn giữ nguyên hướng dịch, trung vị độ lớn thay đổi là 2,285 và 2,946. Do đó ngưỡng khóa xa 0,5 (Gemma: 0,03 và 0,97 trên Devign, 0,99 và 0,61 trên ReVeal) làm đổi ít quyết định ngay cả khi điểm dịch nhất quán.

**Đối chiếu trên cùng từng hàm.** Trên cùng các hàm, mức dịch điểm do đảo nhãn ví dụ có dấu ngược nhau giữa hai cấu hình ở 1.709 trên 2.732 trường hợp trên Devign (62,55%, KTC 95% từ 60,66 đến 64,38%) và 1.226 trên 2.274 trên ReVeal (53,91%, từ 50,98 đến 56,93%). Các số này gồm cả các mức dịch nhỏ; khi cả hai mức dịch lớn hơn 0,01 về độ lớn, tỷ lệ là 256 trên 465 và 245 trên 391, nhưng các tập con này được chọn theo đầu ra của mô hình và chỉ dùng để kiểm tra độ nhạy. Tại ngưỡng đã khóa, cả hai quyết định cùng đổi chỉ ở 65 và 37 hàm. Trong số này, 35 (KTC 95% từ 41,2 đến 66,2%) và 28 (từ 58,3 đến 91,7%) thay đổi ngược chiều nhau. Tỷ lệ này là xác suất có điều kiện khi cả hai quyết định cùng đổi, không nên so với tỷ lệ trên toàn bộ hàm mà bỏ qua mẫu số. Không số đếm hướng nào trong số này xác định được cơ chế, và việc điểm dịch theo nhãn mới tự nó không bảo đảm tăng xếp hạng.

**Độ dài và pair-rank trên PrimeVul.** Trên các cặp kiểm định, hàm có lỗ hổng ngắn hơn bản vá ở 455 trên 551 cặp, nên trước khi đọc nhãn kiểm thử chúng tôi cố định quy tắc "xếp hàm ngắn hơn là có lỗ hổng"; quy tắc này chỉ áp dụng được khi đã biết cả hai phiên bản của cặp. Trên các cặp kiểm thử, quy tắc này đạt pair-rank 0,8517, cao hơn PQVE34 (0,7315) và LAVE147 (0,6456). Bảng 10 tách pair-rank theo chiều chênh lệch độ dài. Chênh lệch LAVE147 − PQVE34 cộng lại là −52 điểm cặp ở nhóm bản vá dài hơn, +6 ở nhóm ngắn hơn và −1,5 ở các cặp bằng độ dài, tổng −47,5 điểm trên 553 cặp, tức mức chênh −8,59 điểm phần trăm ở Bảng 6. Khi bản vá ngắn hơn, khoảng của cả hai mô hình đều chứa 0,5.

**Bảng 10. Pair-rank trên tập kiểm thử PrimeVul theo chiều độ dài.** Độ dài là số token của hàm trước khi cắt; 60 cặp có hàm bị cắt ở 3.000 token.

| Nhóm | Số cặp | PQVE34 | LAVE147 | LAVE147 − PQVE34 |
|---|---:|---:|---:|---:|
| Bản vá dài hơn | 455 | 0,791 [0,754; 0,828] | 0,677 [0,635; 0,720] | −0,114 [−0,164; −0,064] |
| Bản vá ngắn hơn | 66 | 0,439 [0,318; 0,559] | 0,530 [0,409; 0,652] | +0,091 [−0,031; 0,215] |
| Bằng độ dài | 32 | 0,484 [0,313; 0,656] | 0,438 [0,281; 0,594] | −0,047 [−0,281; 0,188] |
| Có hàm bị cắt | 60 | 0,658 [0,533; 0,775] | 0,650 [0,517; 0,767] | −0,008 [−0,183; 0,158] |
| Không bị cắt | 493 | 0,740 [0,701; 0,778] | 0,645 [0,603; 0,688] | −0,095 [−0,142; −0,047] |

Một phân tích độ nhạy theo cơ cấu mẫu đặt lại trọng số cho hai nhóm khác độ dài. Trên 521 cặp khác độ dài, chênh lệch là −0,0883 [−0,1355; −0,0421]; đặt trọng số bằng nhau cho nhóm bản vá dài hơn và ngắn hơn cho −0,0117 [−0,0796; 0,0553] (PQVE34 0,6153, LAVE147 0,6036; quy tắc độ dài đạt 0,5 do cách đặt trọng số). Việc đặt lại trọng số làm chênh lệch dịch +0,0766 [0,0264; 0,1276], và chênh lệch ở nhóm bản vá dài hơn trừ chênh lệch ở nhóm ngắn hơn là −0,2052 [−0,3377; −0,0705]. Ở mức hàm, riêng độ dài lấy dấu âm xếp hạng các hàm với AUROC 0,516. Phép so này cho thấy chênh lệch pair-rank phụ thuộc vào cơ cấu độ dài của mẫu; nó không loại bỏ mọi ảnh hưởng của độ dài và không cho thấy mô hình dựa vào độ dài. Ở 442 trên 553 cặp (79,9%), cả hai hàm nằm cùng phía ngưỡng với cả hai mô hình; trong các cặp này, một tập con mô tả phụ thuộc đầu ra mô hình, chênh lệch là −0,0690 [−0,1225; −0,0170].

**Trạng thái cặp.** Tại ngưỡng riêng, PQVE34 có 34 cặp đúng cả hai, 2 cặp sai cả hai, 67 cặp cùng bị gắn cờ và 450 cặp cùng không bị gắn cờ; LAVE147 có 61, 22, 334 và 136. Như vậy LAVE147 tăng 27 cặp đúng cả hai, tăng 20 cặp sai cả hai và giảm 47 cặp có hai hàm cùng phía ngưỡng. Pair-correct phụ thuộc vào các ngưỡng này, còn thứ tự hai điểm trong cặp, và do đó pair-rank, thì không.

**Chuyển mô hình và trùng dự án.** Khi áp lên PrimeVul mà không fit lại, các mô hình fit trên Devign và ReVeal xếp hạng hàm PrimeVul ở mức ngẫu nhiên hoặc thấp hơn (AUROC 0,454 đến 0,499); PQVE34 chuyển từ Devign đạt pair-rank 0,529 [0,487; 0,571], không có bằng chứng rõ vượt 0,5. Phép chuyển này chỉ chuyển được một phần quy trình: embedding CodeT5 được tính lại, và khối điểm của LAVE147 dùng kho truy hồi PrimeVul và điểm E1. Với siêu dữ liệu hiện có, 17 cặp kiểm thử PrimeVul thuộc dự án cũng có trong Devign hoặc ReVeal và 536 cặp chưa xác định được, quá ít để so sánh.

## 5. Thảo luận

**Phản ứng với ngữ cảnh và xếp hạng.** Cả hai cấu hình đều phản ứng với nhãn ví dụ, và không cấu hình nào đổi dự đoán khi prompt được lặp nguyên. Phản ứng có dạng khác nhau. Với Qwen, thêm ví dụ có nhãn làm tăng tỷ lệ dự đoán dương và đảo nhãn làm đổi nhiều quyết định, phần lớn ngược nhãn mới, mà không cải thiện xếp hạng; ví dụ ngẫu nhiên xếp hạng tốt ngang ví dụ truy hồi. Với Gemma, trên cùng các hàm và cùng nội dung người dùng, thêm ví dụ làm tăng AUROC, và điểm dịch theo nhãn mới ở phần lớn các hàm, dù ngưỡng khóa xa 0,5 khiến ít lần dịch trở thành thay đổi quyết định. Khác biệt giữa hai cấu hình nằm ở bước thêm ví dụ, không ở bước thêm đồ thị (Bảng 7). Vì hai cấu hình khác nhau đồng thời ở trọng số mô hình, chỉ dẫn hệ thống và môi trường chạy, các kết quả này cho biết khác biệt phát sinh ở đâu nhưng không cho biết yếu tố nào tạo ra nó.

**Số đếm hướng cho biết gì và không cho biết gì.** Số dự đoán bị đổi không cho biết một thành phần prompt có giúp ích hay không: thay đổi theo cả hai chiều có thể giữ nguyên AUROC, và điểm có thể dịch nhất quán mà không vượt ngưỡng. Vì vậy chúng tôi báo cáo riêng hướng dịch điểm, thay đổi quyết định tại ngưỡng khóa và thay đổi AUROC. Riêng nhãn, không qua mô hình, chỉ xếp hạng tốt hơn ngẫu nhiên một chút (AUROC khoảng 0,55), nên làm theo nhãn tự nó không phải đường dẫn tới xếp hạng tốt hơn. Trong dữ liệu này, việc điểm Gemma dịch theo nhãn mới và mức tăng xếp hạng ở bước ví dụ xuất hiện cùng nhau, nhưng không phân tích nào kiểm tra điều này có quan hệ nhân quả hay không.

**Giá trị ngoài đặc trưng có giám sát.** Bộ phân loại có giám sát trên embedding đóng băng vẫn vượt xa mọi prompt: SUP-LR đạt AUROC 0,6559 và 0,7709 so với 0,5305 và 0,5662 của Qwen B2 và 0,5896 và 0,6071 của Gemma B2. SUP-LR cần tập huấn luyện có nhãn, điều prompt không cần, còn LAVE cần tám đến mười bốn lượt gọi một mô hình 26 đến 30 tỷ tham số cho mỗi hàm. Các phép kiểm đã đăng ký chưa xác nhận điểm prompt bổ sung MCC cho một bộ phân loại đã khai thác mã nguồn: E1 cho −0,0047 [−0,0478; 0,0376], E2c cho +0,0094 [−0,0163; 0,0347] và −0,0122 [−0,0511; 0,0268]. Các khoảng này rộng, cho phép cả mức tăng 0,02 lẫn mức giảm cỡ tương đương; chúng không cho thấy hai phương pháp tương đương. Trên PrimeVul, tám điểm có bổ sung thông tin xếp hạng (ΔAUROC LAVE45 − PQVE34 +0,0096 [0,0035; 0,0156], mô tả), nhưng quá nhỏ để thay đổi quyết định ở biên đã đăng ký. Mức tăng MCC của kết quả phát triển đến từ các tập kiểm thử đã được xem khi phát triển phương pháp.

**Đánh giá theo cặp.** Trên PrimeVul, LAVE147 phân loại đúng cả hai hàm trong cặp thường hơn PQVE34, nhưng xếp hàm có lỗ hổng trên bản vá ít hơn. Chênh lệch xếp hạng nằm ở các cặp có bản vá dài hơn, và thu về một khoảng quanh 0 khi hai chiều độ dài có trọng số bằng nhau. Một quy tắc đơn giản ưu tiên hàm ngắn hơn xếp hạng cặp tốt hơn mọi mô hình đã fit trên mẫu này. Do đó kết quả mức cặp trên bộ dữ liệu này cần được đọc cùng cơ cấu độ dài của các cặp và tỷ lệ dự đoán dương tại ngưỡng đã chọn.

## 6. Các đe dọa đến tính hợp lệ

**Phạm vi.** Nghiên cứu đầu dùng một checkpoint Qwen trên Devign và ReVeal. Phần mở rộng đánh giá Qwen trên dữ liệu theo cặp của PrimeVul và Gemma trên các hàm Devign và ReVeal đã được xem trước. Thiết kế của chúng tôi không có phép đánh giá Gemma trên PrimeVul. Hai cấu hình khác nhau không chỉ ở trọng số mô hình, và kết quả theo cặp phụ thuộc vào cơ cấu của mẫu này. Nhận định rằng ví dụ ngẫu nhiên xếp hạng tốt ngang ví dụ truy hồi chỉ đúng với Qwen; với Gemma, B2 vượt B2-rand 0,0303 và 0,0365 AUROC. B2 cũng cần một kho ví dụ có nhãn.

**Tính hợp lệ nội tại.** Chúng tôi đã xem dữ liệu kiểm thử Qwen của B0, B1 và B2 trước lần đăng ký đầu, và chỉ số kiểm thử Gemma-4 từ lượt chạy qua API trước lần đăng ký thứ hai; các phép so liên quan là phân tích trên dữ liệu đã có. Ngưỡng B0/B1 hồi cứu làm đổi các kết quả phụ thuộc ngưỡng, nhất là trên Devign. Chúng tôi sửa bộ dựng B1-full và fit lại SUP-LR sau khi tiếp xúc dữ liệu kiểm thử, và sửa đặc trưng nền của E2c sau các bảng kiểm thử E2 đầu tiên; mỗi thay đổi đều có ngày và được báo cáo kèm tác động. Ở E1, mã băm điểm kiểm thử được commit một phút sau khi ghép nhãn, nên chúng tôi không có bản ghi độc lập cố định điểm E1 trước khi ghép nhãn. Cả ba mô hình E1 chọn mức phạt mạnh nhất trong lưới. Các phân tích hậu kiểm ở Mục 4.6 được xác định trước khi đọc nhãn chúng dùng, nhưng sau khi đã có kết quả đăng ký.

**Tính hợp lệ cấu trúc.** Nhãn mức hàm của bộ dữ liệu có thể sai hoặc thiếu ngữ cảnh từ các hàm khác. Lọc trùng lặp xử lý phần trùng với dữ liệu huấn luyện nhận diện được. Đánh giá 30 trường hợp chủ yếu phản ánh độ tương tự chức năng, còn mức liên quan về cơ chế và nhiễu nhãn để dành cho đợt đánh giá lớn hơn. Số đếm hướng dịch điểm không xác định cơ chế mô hình dùng ví dụ.

**Tính hợp lệ thống kê.** Các khoảng đã đăng ký của E1 và E2c rộng so với biên; chạy lại cùng 553 cặp PrimeVul không thêm quan sát độc lập nào. Các khoảng hậu kiểm không hiệu chỉnh cho nhiều phép so, và một số tập con hậu kiểm được chọn theo đầu ra mô hình. Các lượt API lịch sử (Phụ lục D) chỉ là bối cảnh thăm dò vì đầu ra có thể đổi với cùng prompt.

## 7. Kết luận

Thêm một ví dụ truy hồi có nhãn vào prompt đã chứa đồ thị cải thiện xếp hạng hàm có lỗ hổng với một cấu hình mô hình nhưng không với cấu hình kia. Trên cùng các hàm Devign và ReVeal với cùng nội dung người dùng, khác biệt giữa hai cấu hình phát sinh ở bước thêm ví dụ, không ở bước thêm đồ thị. Cả hai cấu hình phản ứng với nhãn ví dụ theo hai hướng ngược nhau, và phản ứng thể hiện ở điểm ngay cả khi quyết định phân loại không đổi. Trong các phép kiểm đã đăng ký trên các cặp PrimeVul mới với Qwen và trên Devign, ReVeal với Gemma, kết hợp điểm prompt với đặc trưng có giám sát chưa xác nhận được lợi ích MCC, và trên PrimeVul chênh lệch xếp hạng mức cặp phụ thuộc vào chiều chênh lệch độ dài. Vì vậy cần báo cáo riêng độ nhạy với ví dụ, khả năng xếp hạng và giá trị phân loại bổ sung để đánh giá một thành phần prompt có giúp ích hay không. Các kết luận này giới hạn trong các checkpoint, cách dựng prompt và bộ dữ liệu đã nghiên cứu. Giao thức và artifact phân tích có tại [bản đăng ký OSF](https://osf.io/hpwyc/) (DOI 10.17605/OSF.IO/HPWYC) và [kho mã của dự án](https://github.com/kazunguyen/GRACE-summary); phần mở rộng được đăng ký là [OSF 5fb7r](https://osf.io/5fb7r) (DOI 10.17605/OSF.IO/5FB7R), với đầu vào, trọng số và kết quả đã khóa trong [kho LAVE](https://github.com/HuuHieu03/lave-vulnerability-detection).

## Khai báo

**Sử dụng công cụ AI tạo sinh.** Trong quá trình thực hiện, các tác giả dùng Claude (Anthropic), một trợ lý AI sử dụng qua Claude Code, để soạn và kiểm tra mã phân tích, đối chiếu số liệu báo cáo với tệp nguồn và biên tập ngôn ngữ bản thảo. Thiết kế đã đăng ký, quy tắc quyết định và diễn giải kết quả là của các tác giả. Các tác giả đã rà soát và chỉnh sửa mọi nội dung được tạo ra; mỗi tác giả tự xác minh phân tích và văn bản thuộc phần việc của mình, và các tác giả chịu hoàn toàn trách nhiệm về nội dung. Khai báo này sẽ được điều chỉnh theo quy định của tạp chí được chọn.

**Dữ liệu và mã nguồn.** Bản đăng ký, mã phân tích, điểm từng hàm và script tái tạo có tại các liên kết ở Mục 7 và Phụ lục G. Nhãn của bộ dữ liệu không lưu trong các tệp điểm công khai; script dựng lại lấy nhãn từ các tập chia đã công bố của PrimeVul, Devign và ReVeal.

## Tài liệu tham khảo

1. Lu, G., Ju, X., Chen, X., Pei, W., and Cai, Z. (2024). GRACE: Empowering LLM-based software vulnerability detection with graph structure and in-context learning. *Journal of Systems and Software*, 212, 112031. [DOI](https://doi.org/10.1016/j.jss.2024.112031)
2. Zhou, Y., Liu, S., Siow, J., Du, X., and Liu, Y. (2019). Devign: Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks. *NeurIPS*. [Paper](https://arxiv.org/abs/1909.03496)
3. Chakraborty, S., Krishna, R., Ding, Y., and Ray, B. (2022). Deep Learning Based Vulnerability Detection: Are We There Yet? *IEEE Transactions on Software Engineering*. [Paper](https://arxiv.org/abs/2009.07235)
4. Wang, Y., Wang, W., Joty, S., and Hoi, S. C. H. (2021). CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models for Code Understanding and Generation. *EMNLP*. [Paper](https://aclanthology.org/2021.emnlp-main.685/)
5. Min, S., et al. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? *EMNLP*. [Paper](https://aclanthology.org/2022.emnlp-main.759/)
6. Ding, Y., et al. (2024). Vulnerability Detection with Code Language Models: How Far Are We? [Preprint](https://arxiv.org/abs/2403.18624)
7. Kaniewski, S., Krämer, T., Bächle, J., Enzweiler, M., Menth, M., and Heer, T. (2026). Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection. [Preprint](https://arxiv.org/abs/2609.37669)
8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., and Ma, T. (2023). Larger language models do in-context learning differently. [Preprint](https://arxiv.org/abs/2303.03846)
9. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
10. Google DeepMind (2026). Gemma 4 model card, gemma-4-26B-A4B-it. [Model card](https://huggingface.co/google/gemma-4-26B-A4B-it), Apache-2.0, truy cập ngày 13/12/2026.
11. Stoltman, A., Tang, J., and Cai, H. (2026). Representation Matters: An Empirical Study of Program Representations for LLM Vulnerability Reasoning. [Preprint](https://arxiv.org/abs/2606.25356)
12. Cichoń, M., and Dmitruk, B. (2026). A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks. *NeurIPS 2026 Workshop on Trust-AI-Eval (TAE): Can We Trust AI Evaluation?*, paper 0283. [OpenReview](https://openreview.net/forum?id=3ieGYJTqzG) · [arXiv:2609.32890v2](https://arxiv.org/abs/2609.32890)
13. Bian, Y., Li, S., Wang, H., Chen, Y., Yang, Z., and Cui, Z. (2026). Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection. [Preprint](https://arxiv.org/abs/2611.24489)

## Phụ lục A. Độ nhạy với mẫu trùng tập huấn luyện

Sau khi loại các hàm trùng khớp và gần trùng với mã huấn luyện, ΔAUROC của Qwen B2 − B0 là −0,0204 [−0,0385; −0,0022] trên Devign và −0,0242 [−0,0593; 0,0105] trên ReVeal. Với ngưỡng đăng ký, ΔMCC là +0,0179 [−0,0211; 0,0573] và −0,0273 [−0,0695; 0,0168]; với ngưỡng hồi cứu, −0,0497 [−0,0940; −0,0049] và −0,0339 [−0,0737; 0,0068]. Các khoảng AUROC vẫn loại trừ mức tăng 0,02, và khoảng MCC Devign theo ngưỡng đăng ký vẫn cho phép mức tăng 0,03.

## Phụ lục B. Bằng chứng đồ thị và ví dụ tương phản (hậu kiểm)

Với biến thể đồ thị tập trung vào bằng chứng B1-H2 so với B1, nhóm có bằng chứng đồ thị cho ΔAUROC +0,031 [−0,004; 0,065] (934 hàm Devign) và +0,061 [−0,008; 0,127] (408 hàm ReVeal); nhóm không có bằng chứng cho +0,002 [−0,014; 0,019] và +0,002 [−0,020; 0,024]. Cấu hình cặp tương phản B3 dùng một cặp cố định cho mỗi bộ; so với B2 tại 0,5, cấu hình này làm đổi tỷ lệ dự đoán dương −1,10 và +17,02 điểm phần trăm và AUROC +0,0047 [−0,0135; 0,0228] và −0,0369 [−0,0650; −0,0079].

Sau phân tích đã đăng ký, chúng tôi chạy lại họ B3 với cặp chọn riêng cho từng hàm đích (B3v2). Trên Devign, mỗi cặp nối một hàm huấn luyện có lỗ hổng với hàm không có lỗ hổng khớp phiên bản đã vá; ReVeal không có siêu dữ liệu commit, nên mỗi hàm huấn luyện có lỗ hổng được ghép với hàm không có lỗ hổng được bộ truy hồi xếp cao nhất. Một script theo luật viết phần khác biệt chính, hai người duyệt mô phỏng bằng AI sàng lọc ứng viên (không phải đánh giá của con người), và bộ lọc độ dài giữ 84 trên 219 cặp Devign và 201 trên 1.522 cặp ReVeal. Ba trong bốn ngưỡng kiểm định nằm ở biên lưới. So với B2, B3v2 làm đổi AUROC −0,0023 [−0,0201; 0,0151] trên Devign và +0,0274 [−0,0001; 0,0545] trên ReVeal, và MCC −0,0546 [−0,0971; −0,0116] và +0,0207 [−0,0206; 0,0638]. B3v2 không có lượt lặp. [Chênh lệch B3v2](https://github.com/kazunguyen/grace-diagnosis-and-lave/blob/cff656de88ca7622030d79048988dc08d1081d7c/GRACE/B3v2/evidence/b3_deltas.json)

## Phụ lục C. Định tuyến (nghiên cứu đầu, đã đăng ký)

Một bộ phân loại có giám sát trên đặc trưng nền đóng vai trò quyết định mặc định. Chúng tôi so một bộ định tuyến huấn luyện trên tập kiểm định để dự đoán chỗ mô hình sửa đúng quyết định mặc định, một bộ định tuyến theo độ tin cậy, lựa chọn ngẫu nhiên trên 20 seed và một oracle dùng nhãn kiểm thử. Sửa đúng xảy ra khi mô hình sửa một lỗi của quyết định mặc định; làm sai xảy ra khi mô hình thay một quyết định mặc định đúng bằng lỗi. Trên Devign, chuyên gia luôn dự đoán âm và luôn dự đoán dương sửa đúng 764 và 257 trường hợp, làm sai 998 và 713; trên ReVeal là 201/116 và 114/1.843. Oracle đạt độ chính xác 77,27% và 93,36% so với 62,63% và 86,15% của quyết định mặc định. Kiểm tra số sửa đúng đã đăng ký dùng phân vị 95; mã phân tích từng dùng phân vị 97,5, và tiêu chí đạt ở cả hai.

| Bộ dữ liệu | Ngân sách | Số truy vấn | BA bộ định tuyến | BA ngẫu nhiên (trung bình) | Sửa đúng / làm sai của bộ định tuyến |
|---|---:|---:|---:|---:|---:|
| Devign | 5% | 137 | 0,6448 | 0,6336 | 34 / 15 |
| Devign | 10% | 274 | 0,6475 | 0,6280 | 54 / 26 |
| Devign | 25% | 683 | 0,6444 | 0,6109 | 127 / 96 |
| ReVeal | 5% | 114 | 0,6643 | 0,6943 | 47 / 24 |
| ReVeal | 10% | 228 | 0,6402 | 0,6888 | 68 / 41 |
| ReVeal | 25% | 569 | 0,6065 | 0,6651 | 85 / 93 |

Trên cùng các hàm được định tuyến ở mức 10%, B2 chênh với câu trả lời an toàn +0,0057 [−0,0046; 0,0162] độ chính xác cân bằng trên Devign và +0,0578 [0,0323; 0,0854] trên ReVeal, trong khi độ chính xác cân bằng tổng thể trên ReVeal giảm so với chỉ dùng quyết định mặc định (0,6402 so với 0,7030).

## Phụ lục D. Các lượt API lịch sử

Trước khi tái lập với mô hình trọng số mở, chúng tôi thử các biến thể GRACE qua API thương mại. Một lần kiểm tra tái tạo chỉ số của 36 lượt chạy trên toàn bộ tập kiểm thử (18 lượt mỗi bộ) với sai lệch dưới 0,001. MCC kiểm thử dao động từ 0,0510 đến 0,1079 trên Devign và từ −0,0088 đến 0,0706 trên ReVeal qua các cấu hình. Lần kiểm tra ghi nhận sáu nhãn bị đổi với cùng mã băm prompt trong hai lượt gọi và 9.206 phản hồi rỗng từ nhà cung cấp, nên các lượt này chỉ là bối cảnh thăm dò. [Toàn bộ 36 lượt](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/evidence/historical_api_36.csv)

## Phụ lục E. LAVE trên các tập kiểm thử phát triển (hậu kiểm)

Các tập kiểm thử này đã được xem khi phát triển phương pháp. MCC dùng ngưỡng kiểm định của từng mô hình. 149 là LAVE 14 lượt, 47 là cùng mô hình không có tương tác, 34 là PQVE34. Khối trên dùng mức phạt đồng đều, khối dưới phạt tương tác gấp mười.

| Mức phạt | Bộ dữ liệu | Phép so | ΔAUROC | ΔAP | ΔMCC |
|---|---|---|---:|---:|---:|
| Đồng đều | Devign | 149 − 34 | +0,0230 [+0,0099; +0,0367] | +0,0149 [−0,0027; +0,0327] | +0,0613 [+0,0275; +0,0941] |
| Đồng đều | ReVeal | 149 − 34 | +0,0267 [+0,0066; +0,0467] | +0,1295 [+0,0833; +0,1713] | +0,0701 [+0,0227; +0,1174] |
| Đồng đều | Devign | 149 − 47 | +0,0083 [−0,0022; +0,0186] | −0,0038 [−0,0192; +0,0117] | +0,0136 [−0,0163; +0,0428] |
| Đồng đều | ReVeal | 149 − 47 | +0,0171 [−0,0034; +0,0375] | +0,0794 [+0,0390; +0,1142] | +0,0426 [−0,0008; +0,0867] |
| Đồng đều | Devign | 47 − 34 | +0,0147 [+0,0062; +0,0230] | +0,0187 [+0,0086; +0,0287] | +0,0477 [+0,0203; +0,0741] |
| Đồng đều | ReVeal | 47 − 34 | +0,0097 [−0,0018; +0,0214] | +0,0501 [+0,0324; +0,0692] | +0,0274 [−0,0061; +0,0603] |
| Gấp mười | Devign | 149 − 34 | +0,0290 [+0,0182; +0,0401] | +0,0292 [+0,0150; +0,0434] | +0,0428 [+0,0106; +0,0735] |
| Gấp mười | ReVeal | 149 − 34 | +0,0251 [+0,0141; +0,0361] | +0,1096 [+0,0772; +0,1445] | +0,0396 [+0,0001; +0,0783] |
| Gấp mười | Devign | 149 − 47 | +0,0143 [+0,0073; +0,0215] | +0,0104 [+0,0000; +0,0210] | −0,0049 [−0,0322; +0,0224] |
| Gấp mười | ReVeal | 149 − 47 | +0,0154 [+0,0062; +0,0244] | +0,0595 [+0,0363; +0,0846] | +0,0122 [−0,0243; +0,0489] |

Trong phép đối chiếu hậu kiểm với các thành phần cố định, các mô hình không có tương tác không khác nhau về AUROC giữa 14 và 8 lượt (+0,001 [−0,001; 0,002] và +0,002 [−0,007; 0,011]); tương tác làm tăng AP trên ReVeal (149 − 47: +0,080 [0,039; 0,115]; 147 − 45: +0,064 [0,024; 0,101]) và giữ các khoảng Devign quanh 0. [Phạt đồng đều](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen1/benchmark.json) · [Phạt gấp mười](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen10/benchmark.json)

## Phụ lục F. Các tập con của E1 (mô tả đã đăng ký)

**Bảng F1. Các cặp có đồ thị thuộc tính mã cho cả hai hàm (1.048 hàm, 524 cặp, 514 commit).** *Nguồn:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), quần thể `complete_cpg`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0820 [0,0542; 0,1119] | 0,5603 [0,5500; 0,5717] | 0,5587 [0,5483; 0,5748] | 0,0630 [0,0423; 0,0846] | 0,7281 [0,6897; 0,7662] |
| LAVE45 | 0,0916 [0,0639; 0,1218] | 0,5701 [0,5580; 0,5833] | 0,5677 [0,5550; 0,5846] | 0,1031 [0,0776; 0,1300] | 0,6851 [0,6449; 0,7243] |
| LAVE147 | 0,0779 [0,0427; 0,1132] | 0,5746 [0,5568; 0,5934] | 0,5674 [0,5497; 0,5902] | 0,1145 [0,0878; 0,1412] | 0,6412 [0,6004; 0,6825] |
| LAVE147 − PQVE34 | −0,0041 [−0,0479; +0,0399] | +0,0144 [−0,0015; +0,0301] | +0,0087 [−0,0098; +0,0276] | +0,0515 [+0,0172; +0,0840] | −0,0868 [−0,1348; −0,0392] |
| LAVE147 − LAVE45 | −0,0136 [−0,0524; +0,0230] | +0,0045 [−0,0099; +0,0189] | −0,0003 [−0,0184; +0,0183] | +0,0115 [−0,0172; +0,0398] | −0,0439 [−0,0894; +0,0038] |
| LAVE45 − PQVE34 | +0,0095 [−0,0308; +0,0498] | +0,0098 [+0,0037; +0,0157] | +0,0090 [+0,0026; +0,0147] | +0,0401 [+0,0076; +0,0731] | −0,0429 [−0,0802; −0,0057] |

**Bảng F2. Các cặp không có hàm nào bị đánh dấu gần trùng mã huấn luyện (1.030 hàm, 515 cặp, 503 commit).** *Nguồn:* cùng tệp, quần thể `no_near_train`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0849 [0,0571; 0,1134] | 0,5607 [0,5505; 0,5725] | 0,5611 [0,5501; 0,5776] | 0,0660 [0,0450; 0,0874] | 0,7262 [0,6867; 0,7645] |
| LAVE45 | 0,0933 [0,0650; 0,1229] | 0,5689 [0,5569; 0,5822] | 0,5685 [0,5555; 0,5862] | 0,1029 [0,0774; 0,1305] | 0,6913 [0,6507; 0,7323] |
| LAVE147 | 0,0644 [0,0294; 0,0986] | 0,5669 [0,5492; 0,5849] | 0,5574 [0,5391; 0,5816] | 0,1029 [0,0778; 0,1292] | 0,6369 [0,5961; 0,6777] |
| LAVE147 − PQVE34 | −0,0205 [−0,0638; +0,0222] | +0,0062 [−0,0090; +0,0212] | −0,0038 [−0,0230; +0,0158] | +0,0369 [+0,0039; +0,0699] | −0,0893 [−0,1381; −0,0405] |
| LAVE147 − LAVE45 | −0,0288 [−0,0661; +0,0073] | −0,0020 [−0,0164; +0,0112] | −0,0112 [−0,0292; +0,0073] | +0,0000 [−0,0289; +0,0289] | −0,0544 [−0,1010; −0,0078] |
| LAVE45 − PQVE34 | +0,0083 [−0,0315; +0,0500] | +0,0081 [+0,0022; +0,0143] | +0,0074 [+0,0007; +0,0137] | +0,0369 [+0,0039; +0,0720] | −0,0350 [−0,0716; +0,0000] |

## Phụ lục G. Nguồn gốc các số liệu

| Kết quả | Vị trí (kho mã, commit) |
|---|---|
| Bảng 2 và 3, Mục 4.2, Mục 4.5, Phụ lục A và C | GRACE-summary, commit bc4b745: `Runs-management/analysis_pa1_20261111/full_tables/`; bản fit lại SUP-LR trong `reproduction/donor_sup_tol1e8_20261207/` |
| Bảng 4 và 5 | Kho LAVE, commit 7a6e541 (E2a, E2b) và 243fde2 (E2c đã sửa) |
| Bảng 6, Bảng F1 và F2 | Kho LAVE, commit 05fc14f: `docs/osf/e1_test_results_20261211/metrics.csv` |
| Phân tích độ nhạy E1; 14 so với 8 lượt | Kho LAVE, commit 0c71f82 và 243fde2 |
| Mục 4.6, Bảng 7 đến 10 | Kho LAVE, commit 5566fa1: `docs/osf/cpu_analyses_20261214/` (quy tắc trong `RULES.md`), và các phân tích bổ sung ngày 16/12/2026 (bảng 01 đến 11) |
| Phụ lục E | Kho LAVE, commit 536427e: `evaluating/results/` và `LAVE_Ablations/results/` |

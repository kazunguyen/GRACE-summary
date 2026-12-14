# Độ nhạy với prompt và giá trị dự đoán trong phát hiện lỗ hổng bằng LLM: Nghiên cứu tái lập có chẩn đoán GRACE được đăng ký trước, kèm phép kiểm trên PrimeVul và với một họ mô hình thứ hai

## Tóm tắt

Khi dự đoán lỗ hổng của mô hình ngôn ngữ thay đổi vì prompt có thêm đồ thị chương trình hoặc một ví dụ có nhãn, những thay đổi đó có đi kèm xếp hạng tốt hơn hay phân loại tốt hơn không? Chúng tôi xét câu hỏi này với GRACE, phương pháp thêm đồ thị chương trình dạng văn bản và một ví dụ có nhãn được truy hồi vào prompt, và với LAVE, mô hình meta kết hợp điểm của nhiều prompt với đặc trưng có giám sát. Với một checkpoint trọng số mở, Qwen3-Coder-30B-A3B-Instruct lượng tử hóa Q4_K_M, trên tập kiểm thử chính thức của Devign và ReVeal (2.732 và 2.274 hàm), prompt GRACE đầy đủ làm AUROC thay đổi so với prompt chỉ có mã nguồn −0,0100 (KTC 95% [−0,0280; 0,0078]) trên Devign và −0,0079 ([−0,0357; 0,0183]) trên ReVeal; cả hai khoảng đều loại trừ mức tăng 0,02. Kết luận về MCC phụ thuộc bộ ngưỡng. Dù vậy, mô hình phản ứng với nhãn của ví dụ: khi giữ nguyên mã của ví dụ và chỉ đảo nhãn, 20,28% dự đoán trên Devign và 10,69% trên ReVeal thay đổi tại ngưỡng đã khóa, trong khi chạy lặp cùng một prompt không đổi dự đoán nào trong 5.006 hàm. Phần lớn các thay đổi này đi ngược với nhãn mới. Hồi quy logistic trên biểu diễn CodeT5 đóng băng cao hơn prompt đầy đủ 0,1593 MCC trên Devign và 0,1939 trên ReVeal, và thêm điểm prompt vào mô hình meta có giám sát không đạt mức tăng 0,02 MCC tại ngưỡng chung. Nhóm đã xem chỉ số kiểm thử của B0, B1 và B2 trước khi đăng ký trước, nên các phép so này được báo cáo là phân tích trên dữ liệu đã có. Một nghiên cứu đăng ký trước thứ hai sau đó áp dụng LAVE tám lượt gọi, được khóa trên validation, một lần cho 1.106 hàm PrimeVul ghép cặp chưa từng dùng khi phát triển. MCC của nó chênh so với mô hình có giám sát 34 đặc trưng −0,0047 (KTC 95% [−0,0478; 0,0376]), mà quy tắc đã đăng ký xếp là chưa đủ bằng chứng; cả hai mô hình chỉ xếp hạng tốt hơn ngẫu nhiên một chút, và LAVE tách hàm lỗi khỏi bản vá kém hơn mô hình có giám sát. Với Gemma-4-26B-A4B-it trên cùng các hàm Devign và ReVeal, prompt đầy đủ xếp hạng hàm có lỗ hổng tốt hơn prompt chỉ có mã nguồn (ΔAUROC +0,0226 [0,0101; 0,0349] và +0,0487 [0,0245; 0,0728]); đảo nhãn ví dụ làm đổi 9,22% và 12,53% dự đoán, phần lớn theo nhãn mới; và LAVE vẫn không cho chênh lệch MCC rõ ràng. Sau hiệu chỉnh Holm, không phép so nào trong sáu phép so đã đăng ký với Gemma đạt quy tắc quyết định. Như vậy, thay đổi dự đoán do prompt gây ra là phổ biến, nhưng chỉ đi kèm xếp hạng tốt hơn ở một cấu hình mô hình và không chuyển thành mức tăng so với đặc trưng có giám sát. Các kết luận chỉ áp dụng cho các checkpoint, cách dựng prompt và bộ dữ liệu này.

**Từ khóa:** phát hiện lỗ hổng phần mềm, nghiên cứu tái lập có chẩn đoán, đăng ký trước, học trong ngữ cảnh, đồ thị chương trình, PrimeVul, độ nhạy với prompt

## 1. Giới thiệu

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) phân loại từng hàm bằng cách đưa mã nguồn, đồ thị chương trình ở dạng văn bản và các ví dụ tương tự có nhãn vào mô hình ngôn ngữ. Lu và cộng sự báo cáo kết quả cải thiện với GPT-4 trên Devign (FFmpeg+Qemu), ReVeal và Big-Vul. Chúng tôi kiểm tra liệu kết quả đó có lặp lại với một mô hình trọng số mở có checkpoint và cấu hình suy luận được ghi lại hay không. Cụ thể, mỗi thành phần thêm vào prompt có giúp mô hình xếp các hàm có lỗ hổng lên cao hơn hay chủ yếu làm đổi tần suất dự đoán có lỗ hổng?

Chúng tôi bắt đầu từ prompt chỉ có mã nguồn, lần lượt thêm đồ thị của hàm mục tiêu và một ví dụ truy hồi. Các phép so sánh riêng thay đồ thị, mã ví dụ hoặc nhãn ví dụ. Chúng tôi cũng so bộ phát hiện này với các bộ phân loại có giám sát học từ nhãn của bộ dữ liệu. Cặp mô hình kết hợp kiểm tra điểm LLM có giúp ích sau khi truy vấn hay không. Thí nghiệm định tuyến kiểm tra khả năng nhận ra trước mẫu nào đáng truy vấn.

Bài báo có bốn đóng góp. Thứ nhất, tái lập prompt GRACE trên một checkpoint trọng số mở có cấu hình được ghi lại, và báo cáo khoảng tin cậy bootstrap ghép cặp theo cụm trên toàn bộ tập kiểm thử chính thức của Devign và ReVeal. Thứ hai, tách riêng tác động của nhãn ví dụ: phép đảo nhãn giữ nguyên mã của hàm đích và của ví dụ, còn lượt chạy lặp cùng một prompt đo mức dự đoán tự thay đổi khi không có can thiệp nào. Thứ ba, báo cáo chất lượng xếp hạng (AUROC) tách khỏi quyết định tại một ngưỡng cụ thể (MCC và tỷ lệ dự đoán dương), để một prompt chỉ khiến mô hình đoán "có lỗ hổng" thường xuyên hơn không bị hiểu nhầm là phân biệt tốt hơn. Bộ artifact giữ cả ngưỡng đăng ký lẫn ngưỡng hồi cứu và dựng lại các bảng so sánh chẩn đoán từ điểm đã lưu. Thứ tư, một nghiên cứu đăng ký thứ hai (Mục 3.6, 4.8 và 4.9) kiểm tra mô hình meta thăm dò ở Mục 4.7 trên PrimeVul, bộ dữ liệu không dùng khi phát triển mô hình, và lặp lại các phép chẩn đoán chính với một mô hình thuộc họ khác. Ngưỡng và trọng số mô hình được commit trước khi chấm bất kỳ prompt kiểm thử nào.

Câu hỏi chung của các phần là: khi nào thay đổi dự đoán do ngữ cảnh gây ra đi kèm xếp hạng hoặc phân loại tốt hơn. Một thành phần prompt có thể làm đổi nhiều dự đoán mà không đổi AUROC, chẳng hạn khi đẩy điểm qua ngưỡng theo cả hai chiều. Vì vậy, với từng thành phần, chúng tôi báo cáo số dự đoán bị đổi, chiều đổi, và điều xảy ra với xếp hạng và với MCC tại ngưỡng đã khóa.

**Mức của từng kết quả.** Mỗi kết quả được gắn một trong ba nhãn. Kết quả *chính* là các phép so có quy tắc quyết định đã đăng ký: Bảng B ở nghiên cứu đầu (kèm lưu ý tiếp xúc ở Mục 3.5) và các phép so E1, E2 đã đăng ký (Mục 4.8 và 4.9). Kết quả *phụ* được nêu trong bản đăng ký dưới dạng phân tích mô tả hoặc độ nhạy. Kết quả *thăm dò* được thêm sau khi đã biết kết quả kiểm thử tương ứng; Mục 4.7, 4.10 và Phụ lục B, D, E là thăm dò. Với mỗi kết quả, chúng tôi cũng nêu phần dữ liệu kiểm thử nào đã được xem trước.

## 2. Bối cảnh và công trình liên quan

Các bộ phát hiện dựa trên đồ thị như [Devign](https://arxiv.org/abs/1909.03496) và [ReVeal](https://arxiv.org/abs/2009.07235) học từ cấu trúc chương trình. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) đưa đồ thị dạng văn bản vào mô hình ngôn ngữ và truy hồi ví dụ theo độ tương tự. GRACE đã từng được đánh giá lại với mô hình trọng số mở. [Kaniewski và cộng sự](https://arxiv.org/abs/2609.37669) tái lập nhiều bộ phát hiện có truy hồi và, ở một câu hỏi nghiên cứu, chạy GRACE trên 5.480 cặp PrimeVul với các mô hình nền trọng số mở. Họ đánh giá bằng độ chính xác theo cặp và F1; cấu hình GRACE tốt nhất đạt độ chính xác theo cặp 0,17, và các phép bỏ thành phần của họ chỉ xét các bộ phát hiện khác. Nghiên cứu của chúng tôi khác ở điều được thay đổi và cách đo. Chúng tôi đổi từng thành phần prompt trên tập chia gốc của Devign và ReVeal, chỉ đảo hoặc bỏ nhãn của ví dụ, chạy lặp prompt giống hệt để đo mức tự thay đổi, so với mốc có giám sát trên cùng các hàm, và báo cáo AUROC và xếp hạng trong cặp, hai chỉ số không phụ thuộc ngưỡng, bên cạnh MCC tại ngưỡng đã khóa. Phép kiểm PrimeVul của chúng tôi nhỏ hơn (553 cặp sau khi bỏ phần trùng với Devign, ReVeal và các cặp đánh giá trước) và đánh giá một mô hình meta chứ không phải bản thân GRACE.

Ba nghiên cứu gần đây liên quan trực tiếp đến cách đo của chúng tôi. [Stoltman và cộng sự](https://arxiv.org/abs/2606.25356) so các cách biểu diễn chương trình trong prompt LLM trên 107 ca lấy từ PrimeVul và thấy prompt chỉ có đồ thị tốt hơn prompt mã nguồn kèm đồ thị, mà họ quy cho hiện tượng loãng ngữ cảnh. Nghiên cứu của họ dùng prompt chỉ có đồ thị và độ chính xác trên các câu trả lời hợp lệ, còn chúng tôi thêm đồ thị vào mã nguồn như GRACE và đo AUROC trên toàn bộ điểm; hai thiết kế trả lời hai câu hỏi khác nhau. Trong thiết lập của chúng tôi, đồ thị không làm tăng xếp hạng một cách nhất quán ở cả hai mô hình. [Cichoń và Dmitruk](https://arxiv.org/abs/2609.32890) chỉ ra trên các bộ dữ liệu ghép cặp rằng điểm cấp hàm phản ánh tần suất mô hình báo lỗi nhiều hơn là độ đúng cấp cặp, và hai hàm trong một cặp nhận cùng câu trả lời thường xuyên hơn mức độc lập. Vì vậy chúng tôi báo cáo tỷ lệ dự đoán dương và bốn trạng thái cặp (đúng cả hai, sai cả hai, cùng đoán có lỗi, cùng đoán không lỗi) bên cạnh MCC. [Bian và cộng sự](https://arxiv.org/abs/2611.24489) báo cáo rằng các bộ phát hiện trên PrimeVul thường chấm bản vá cao hơn hàm lỗi và quy nguyên nhân chủ yếu cho độ dài hàm; vì vậy chúng tôi tách xếp hạng trong cặp theo chênh lệch độ dài trong từng cặp (Mục 4.10).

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

Trong thí nghiệm định tuyến, một bộ phân loại có giám sát trên các đặc trưng nền đưa ra quyết định mặc định (bộ cổng). Chúng tôi so bộ định tuyến theo lợi ích dự kiến học trên tập xác thực, bộ định tuyến theo độ tin cậy, cách chọn ngẫu nhiên với 20 seed và một đối chứng lý tưởng (oracle) dùng nhãn kiểm thử để tìm những ca LLM có thể sửa. Trong mỗi bộ dữ liệu, các phương án có cùng ngân sách truy vấn. Một ca được sửa khi LLM dự đoán đúng ở mẫu mà mô hình nền dự đoán sai. Một ca phát sinh lỗi khi LLM thay dự đoán đúng của mô hình nền bằng dự đoán sai.

### 3.4 Chỉ số và suy luận thống kê

Chúng tôi tính AUROC từ điểm liên tục và dùng average precision (AP, ghi là AUPRC trong bảng) để tóm tắt đường cong precision–recall. MCC, độ chính xác cân bằng (BA), F1 và tỷ lệ dự đoán dương được tính tại các ngưỡng đã định. Khi so tỷ lệ dự đoán dương, tất cả các nhánh dùng ngưỡng 0,5. Trên tập xác thực, chúng tôi chọn ngưỡng có MCC cao nhất trong lưới 0,01 đến 0,99, bước 0,01. Nếu nhiều ngưỡng cùng đạt MCC cao nhất, chọn ngưỡng gần 0,5 nhất. B2-flip và B2-rep dùng ngưỡng của B2. Với B0/B1, chúng tôi đánh giá riêng bộ ngưỡng đăng ký và bộ ngưỡng hiệu chỉnh hồi cứu.

Chúng tôi ghép điểm theo ID kiểm thử và tính khoảng tin cậy phân vị 95% từ 5.000 lượt bootstrap ghép cặp theo cụm (seed 20261117). Đơn vị lấy mẫu lại là commit trên Devign (2.068 cụm kiểm thử) và mã băm tệp nguồn trên ReVeal (646 cụm). Biên cải thiện là 0,02 AUROC và 0,03 MCC cho các phép so prompt, 0,15 MCC cho SUP-LR so với B2, và 0,02 MCC cho phép so hai mô hình kết hợp. Kết luận theo biên dựa trên khoảng tin cậy. Kiểm định McNemar hai phía so lỗi phân loại ghép cặp tại ngưỡng của từng hàng MCC. Giá trị p McNemar kiểm định chênh lệch lỗi ghép cặp, không phải kiểm định ΔMCC. Hai arm có thể dùng ngưỡng riêng và tỷ lệ dự đoán dương khác nhau. Bảng B dùng p Holm của sổ phân tích theo họ 22 phép cho mỗi bộ ngưỡng B0/B1. Họ này gồm cả hai phép thăm dò B2/B3 và B1/B1-H2, cùng phép so P_pre/P_post ở hai ngưỡng riêng chọn trên tập xác thực. Phép so P_pre/P_post đánh giá dự đoán sau truy vấn. H5.3 đánh giá quyết định gọi mô hình trước truy vấn ở một ngân sách cố định. Bộ công cụ hiệu chỉnh theo 18 phép có kết quả, nên p Holm có thể khác.

### 3.5 Đăng ký, mức độ tiếp xúc và sai lệch

Trước khi đăng ký, nhóm đã xem MCC và AUROC trên tập kiểm thử của B0, B1 và B2 ở cả hai bộ dữ liệu, cùng nhãn thô B2-flip của 230 hàm kiểm thử Devign. Lượt B2-flip báo cáo trong bài chạy lại 5 trong 230 hàm này và giữ 225 hàm. Lượt chạy trên tập kiểm thử của mọi nhánh khác, các mốc có giám sát, các mô hình meta và phân tích định tuyến đều diễn ra sau khi đăng ký (lượt suy luận B2-rand trên tập xác thực đã bắt đầu trước đó). Vì vậy, các phép so giữa B0, B1 và B2 được xem là phân tích trên dữ liệu đã có; Bảng A–C ghi rõ nhánh nào đã được xem, và mọi kết quả phụ thuộc ngưỡng được báo theo cả bộ ngưỡng đăng ký lẫn bộ ngưỡng hồi cứu. [Đăng ký OSF](https://osf.io/hpwyc/) · [Bảng kê tiếp xúc](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Hạng mục | Hệ quả khi diễn giải |
|---|---|
| Ngưỡng B0/B1 | Tính lại trên toàn bộ validation diễn ra sau khi đã tiếp xúc test. Chúng tôi giữ các giá trị đăng ký ban đầu và ghi kết quả dùng giá trị cập nhật là hồi cứu. |
| Trình dựng prompt B1-full | Sau khi tiếp xúc tập kiểm thử, chúng tôi sửa trình dựng prompt cho lượt test. Hai phiên bản test khác nhau ở 4.753/5.006 prompt. Bản sửa tái tạo đúng phần đồ thị của cả 5.005 prompt xác thực, nên lượt test đã sửa giữ ngưỡng 0,99 trên Devign và 0,01 trên ReVeal. [Kiểm toán trình dựng prompt](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seed 42/43 | Mỗi lượt gộp bản ghi từ hai cấu hình môi trường chạy. Cả hai dùng SciPy 1.16.3. Seed 44 dùng một cấu hình cho toàn bộ tập kiểm thử ReVeal và cho cùng kết luận theo biên AUROC. Chưa có phép so cùng ID và prompt giữa hai cấu hình. |
| B2-nolabel, B2-labelonly và B2-rep trên tập kiểm thử | Đã đối chiếu bản ghi, mô hình, điểm số và log của sáu tiến trình. Bằng chứng về việc nạp các lớp lên GPU và hồ sơ môi trường của chính các tiến trình này còn thiếu. [Kiểm toán môi trường chạy](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |
| Điểm B2 trong phân tích mô hình meta | Lượt phân tích mô hình meta và định tuyến đầu tiên dùng bản ghi B2 từ trước khi sửa kho ví dụ, đợt sửa này thay ví dụ truy hồi của 28 hàm xác thực và 38 hàm kiểm thử Devign. Chúng tôi chạy lại phân tích đó với điểm B2 đã sửa. Ước lượng trên Devign đổi ở chữ số thập phân thứ ba, không phán quyết nào đổi; ReVeal không bị ảnh hưởng. Mục 4.5 và Phụ lục C báo cáo lượt chạy lại. Phép kiểm số ca sửa của H5.3 dùng phân vị 95% như bản đăng ký; mã phân tích từng dùng phân vị 97,5%, và tiêu chí đạt ở cả hai mức. [Nhật ký thay đổi](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| Tập huấn luyện của SUP-LR | Mốc SUP-LR đầu tiên được fit trên tập train trước khi làm sạch kho. Chúng tôi fit lại trên kho ví dụ đã làm sạch dùng cho truy hồi, để mốc và prompt dùng cùng dữ liệu huấn luyện. Bộ giải cũng được chạy đến hội tụ (tol 10⁻⁸ thay cho mặc định 10⁻⁴), vì nghiệm dừng sớm phụ thuộc thứ tự dòng và máy chạy. Ngưỡng được chọn lại trên tập xác thực (Devign 0,36, ReVeal 0,15). Việc fit lại diễn ra sau khi đã tiếp xúc tập kiểm thử. Ước lượng MCC của SUP-LR − B2 đổi từ 0,1593 thành 0,1534 trên Devign và từ 0,1939 thành 0,1771 trên ReVeal. Trong bốn cách kết hợp tập huấn luyện và tol, chỉ cách dùng kho đã làm sạch với tol 10⁻⁴ cho ước lượng Devign dưới biên 0,15 (0,1425); gói tái lập báo cáo đủ bốn cách. Bảng A và B đặt bản fit đã đăng ký cạnh bản fit lại. Phân tích mô hình meta và định tuyến (Mục 4.5) vẫn dùng đặc trưng của mốc ban đầu. [Nhật ký thay đổi](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| B1-H2 và nhóm B3 | và cặp tương phản là thăm dò theo Phương án 1. Cấu hình B3 được báo cáo dùng một cặp ví dụ cố định cho mỗi bộ dữ liệu. |
| Phạm vi bài hội thảo | Giai đoạn 2 sẽ đánh giá đầy đủ mức độ liên quan về cơ chế và phân xử nhãn. Đợt chấm A/B 30 ca cung cấp kết quả mô tả. |

### 3.6 Phần mở rộng đã đăng ký: PrimeVul và một họ mô hình thứ hai

Sau các phân tích trên, nhóm đăng ký một nghiên cứu thứ hai trước khi chạy ([OSF 5fb7r](https://osf.io/5fb7r), DOI 10.17605/OSF.IO/5FB7R, công khai ngày 10/12/2026 lúc 11:30 UTC). Bản đăng ký này dẫn chiếu bản đăng ký trước và gồm hai phần.

**E1 (PrimeVul, Qwen).** E1 hỏi mô hình meta thăm dò ở Mục 4.7 có bổ sung thông tin trên dữ liệu không tham gia vào việc phát triển nó hay không. Nhóm dùng các hàm ghép cặp của [PrimeVul](https://arxiv.org/abs/2403.18624): mỗi cặp gồm một hàm có lỗ hổng và bản đã vá. Nhóm bỏ các cặp có hai hàm giống hệt nhau sau khi chuẩn hóa token, các cặp có hàm trùng với Devign hoặc ReVeal (trùng hoàn toàn hoặc Jaccard 3-gram token ≥ 0,90), và các cặp lặp lại một cặp đánh giá trước đó. Tập kiểm thử còn 1.106 hàm thuộc 553 cặp từ 541 commit; validation có 1.102 hàm thuộc 551 cặp từ 534 commit. Nhãn cân bằng theo thiết kế. Các thành phần có giám sát và kho truy hồi dùng tập huấn luyện PrimeVul đã làm sạch gồm 8.627 hàm. Qwen chấm tám prompt cho mỗi hàm (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel và B2-rand với seed 42) trên môi trường chạy gốc. PQVE34 dùng 34 đặc trưng có sẵn trước khi gọi LLM. LAVE45 thêm tám điểm và ba tín hiệu suy ra từ B2; LAVE147 thêm 102 tương tác giữa các tín hiệu này với đặc trưng nền. Với mỗi mô hình, nhóm chọn mức phạt L2 theo AP ngoài fold của kiểm định chéo ba fold theo nhóm trên validation, rồi chọn ngưỡng MCC trên điểm ngoài fold. Mã đóng băng là tag `ext20-freeze-v1`. Trọng số và ngưỡng được commit trước khi dựng prompt kiểm thử.

Đại lượng chính là ΔMCC = MCC(LAVE147) − MCC(PQVE34), mỗi mô hình dùng ngưỡng riêng, kèm khoảng tin cậy 95% [L; U] từ bootstrap cụm ghép cặp theo commit (5.000 lần, seed 20261117). Với ước lượng điểm d, thứ tự quyết định đã đăng ký là: U < 0 thì có hại; nếu không, U < 0,02 thì loại trừ mức tăng 0,02; nếu không, L > 0 và d ≥ 0,02 thì có lợi; còn lại là chưa đủ bằng chứng. AUROC, AP, tỷ lệ cặp được phân loại đúng cả hai hàm (đúng cả cặp), tỷ lệ cặp có hàm lỗi được chấm điểm cao hơn bản vá (xếp hạng trong cặp), hai phép so 147 − 45 và 45 − 34, cùng hai tập con đều ở mức mô tả. Hai tập con gồm các cặp mà cả hai hàm đều có đồ thị thuộc tính mã (524 cặp) và các cặp không có hàm nào bị đánh dấu gần trùng mã huấn luyện (515 cặp). Joern không sinh được đồ thị dùng được cho 56 trong 1.106 hàm kiểm thử: 48 lượt kết thúc với lỗi do chính Joern báo, và 8 đồ thị bị bộ lọc chất lượng loại. Tiêu chí độ phủ đã đăng ký chỉ tính loại thứ hai (8/1.058, 0,76%). Quy tắc đếm này được chốt trong OSF update ngày 10/12/2026, sau khi đã biết tỷ lệ thiếu thô và trước khi có bất kỳ điểm kiểm thử nào. Cả 56 prompt đi theo nhánh thiếu đồ thị của trình dựng prompt, và tập con có đủ đồ thị (Phụ lục F) cho thấy ảnh hưởng của việc loại chúng. Joern đánh số nút theo từng lô xử lý, nên cùng một hàm có thể nhận mã nút khác nhau tùy vị trí trong lô. Một phép kiểm trên dữ liệu train, trước mọi lượt gọi mô hình trên PrimeVul, cho thấy điều này làm đổi tới 40/40 prompt; khi đánh số lại nút trong từng hàm thì không prompt nào đổi. Vì vậy mọi prompt PrimeVul dùng cách đánh số nút cục bộ.

**E2 (Devign và ReVeal, Gemma).** E2 lặp lại ba phép chẩn đoán với [Gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it) (GGUF Q4_K_M, bộ chấm llama.cpp native, chữ số 0 và 1 là token đơn, tắt chế độ suy luận) trên cùng các hàm kiểm thử và cùng ví dụ truy hồi của Devign và ReVeal: (a) B2 so với B0, biên 0,02 AUROC và 0,03 MCC; (b) độ nhạy nhãn ròng d, bằng tỷ lệ đổi dự đoán khi đảo nhãn trừ tỷ lệ đổi khi chạy lặp tại ngưỡng B2 đã khóa, so với mốc 0,15; (c) LAVE147 so với PQVE34, fit lại trên điểm validation của Gemma. Ngưỡng B0 và B2 lấy từ validation của Gemma; B2-flip và B2-rep dùng ngưỡng của B2. Mỗi phép so có một kiểm định một phía với p-value bootstrap cụm quy tâm về giả thuyết không (commit trên Devign, tệp nguồn trên ReVeal), và phương pháp Holm hiệu chỉnh sáu p-value. Theo thiết kế, E1 dùng 17.664 lượt gọi mô hình (tám prompt cho mỗi hàm trong 1.102 hàm validation và 1.106 hàm kiểm thử) và E2 dùng 85.094 lượt (chín nhánh trên 5.006 hàm kiểm thử và tám nhánh trên 5.005 hàm validation). Các số này không gồm các lượt kiểm tra kỹ thuật trước mỗi lần chạy và đầu ra của các phiên bị loại (dưới đây). Prompt của Gemma trùng prompt của Qwen ở mọi nhánh, nhưng Gemma chạy với thêm một chỉ dẫn hệ thống trên runtime native mới hơn. Một phép kiểm trước khi chạy, chấm lại 600 prompt Qwen trên runtime đó, cho tương quan Spearman 0,976 với điểm gốc và đồng thuận 95,3% tại các ngưỡng đã đăng ký, dưới mức dự kiến 0,99 và 98%. Vì vậy E1 giữ runtime Qwen gốc, và chênh lệch Gemma–Qwen chỉ được hiểu là chênh lệch giữa hai cấu hình (mô hình, chỉ dẫn hệ thống và runtime cùng nhau). Trước khi đăng ký, nhóm đã thấy chỉ số của các lượt chạy Gemma-4 tháng 8/2026 trên cùng các hàm kiểm thử Devign và ReVeal, qua API thuê ngoài với prompt GRACE gốc. Vì vậy E2 là một lần tái lập với môi trường chạy mới và giao thức cố định, không phải phép kiểm trên dữ liệu chưa thấy.

**Khóa validation của E1.** Phép tìm out-of-fold theo nhóm chọn C = 0,001 cho cả ba mô hình, là giá trị nhỏ nhất của lưới. AP out-of-fold là 0,5715 với PQVE34, 0,5653 với LAVE45 và 0,5506 với LAVE147, và thứ tự này giữ nguyên ở mọi C trên lưới. Vì mọi giá trị được chọn đều nằm ở biên lưới, một lưới rộng hơn có thể đã chọn mức phạt mạnh hơn; chúng tôi báo cáo bản fit đã khóa và ghi đây là một giới hạn.

**Bảng T. Mốc thời gian của phần mở rộng đã đăng ký (UTC).** Mỗi mốc dẫn tới một commit, nhật ký chạy hoặc OSF update trong repo LAVE và trên OSF 5fb7r.

| Phần | Mốc | Thời điểm | Chứng cứ |
|---|---|---|---|
| Cả hai | Đăng ký công khai | 10/12/2026, 11:30 | OSF 5fb7r |
| E1 | Commit trọng số mô hình và ngưỡng | 11/12, 02:22 | commit `db3fa13` |
| E1 | Bắt đầu chấm kiểm thử | 11/12, 02:41 | nhật ký chạy |
| E1 | Nộp thay đổi cách kiểm runtime | 11/12, 03:23 | OSF update |
| E1 | Ghép nhãn kiểm thử | 11/12, 18:53 | nhật ký phân tích |
| E1 | Commit cùng lúc mã băm điểm và bảng kết quả | 11/12, 18:54 | commit `05fc14f` |
| E2 | Commit ngưỡng Gemma và khóa E2a/E2b | 12/12, 04:58 | commit khóa |
| E2 | Bắt đầu chấm kiểm thử | 12/12, 04:59 | nhật ký chạy |
| E2 | Nộp thay đổi cách kiểm runtime | 12/12, 08:02 | OSF update |
| E2 | Khóa mô hình meta E2c | 12/12, 18:25 | commit khóa |
| E2 | Khóa mã băm điểm kiểm thử | 13/12, 07:13 | commit |
| E2 | Nộp ghi chú về phiên trùng | 13/12, 07:16 | OSF update, trước khi ghép nhãn |

Với E1, chúng tôi không có bản ghi nào cố định điểm kiểm thử trước khi ghép nhãn: mã băm điểm được commit một phút sau khi ghép, cùng với kết quả. Tuy vậy, mô hình và ngưỡng đã được commit trước khi chấm bất kỳ prompt kiểm thử nào, nên điểm kiểm thử không thể phụ thuộc vào nhãn.

| Mục (đăng ký 5fb7r) | Hệ quả cho cách diễn giải |
|---|---|
| Fingerprint môi trường chạy, E1 và E2 | Fingerprint đã đăng ký chứa mã băm (log build, thư viện CUDA đã biên dịch) thay đổi sau mỗi lần biên dịch, nên không phiên mới nào tái tạo được. Vì vậy mỗi phần chỉ biên dịch backend một lần rồi dùng lại; trước mọi lượt gọi, mỗi phiên kiểm phần định danh còn lại của môi trường chạy (mô hình, tokenizer, gói, bộ chấm, GPU và driver). Hai thay đổi này được ghi lại và nộp trước khi có kết quả kiểm thử (OSF update ngày 11 và 12/12/2026). Prompt, plan, bộ chấm, mô hình, chỉ số và quy tắc quyết định không đổi. |
| Phiên chạy trên đám mây, E2 | Các phiên chạm giới hạn 11 giờ được chạy tiếp chỉ cho các shard còn lại. Năm phiên trùng, bị hủy khi đang chờ bằng một cách không dừng được chúng, có thể đã chạy ngầm; đầu ra của chúng chưa bao giờ được tải về hay sử dụng. Ghi chú này được nộp ngày 13/12/2026, sau khi điểm kiểm thử đã được băm và trước khi ghép nhãn. |
| Đặc trưng SUP, E2c | Các mô hình meta E2c lần đầu được fit, và khóa trước các lượt gọi kiểm thử, trên đặc trưng nền có các cột SUP-LR lấy nhầm từ lần fit của nghiên cứu gốc (tolerance 10⁻⁴) thay vì lần fit đã đăng ký (bank đã làm sạch, tolerance 10⁻⁸). Nhóm phát hiện lỗi sau khi có bảng kiểm thử E2 đầu tiên, commit kế hoạch sửa trước khi tính lại, rồi fit lại cả hai mô hình meta chỉ trên validation với đúng các tệp SUP đã đăng ký; mức phạt và ngưỡng được chọn không đổi. Như vậy lần fit đúng diễn ra sau khi nhãn kiểm thử đã được ghép cho lần chạy đầu, dù không dùng thông tin kiểm thử nào. ΔMCC trên Devign đổi từ +0,00938 thành +0,00937, ReVeal không đổi, và không quyết định nào thay đổi. Việc sửa được ghi trong repo ngày 13 và 14/12/2026 và nộp thành OSF update. |
| Tiếp xúc trước, E2 | Chỉ số Gemma-4 trên cùng các hàm kiểm thử đã có từ các lượt chạy tháng 8 (nêu ở trên). |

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

**Bảng B. Một số phép so ghép cặp trên tập kiểm thử.** Bảng ghi chiều chênh lệch, KTC 95% từ bootstrap ghép cặp theo cụm và kết luận của sổ phân tích theo biên δ. Các hàng MCC có p McNemar hai phía và p hiệu chỉnh Holm. Với các cặp dùng cùng ngưỡng ở cả hai bộ, bảng ghi p Holm theo họ hiệu chỉnh hồi cứu. AUROC tính từ điểm liên tục. Các hàng trong bảng có 0 lượt bootstrap suy biến. *Chiều lấy hiệu:* Δ là nhánh thứ nhất trừ nhánh thứ hai, theo đúng thứ tự ghi ở cột phép so. *Ngưỡng:* “đăng ký” và “hồi cứu” là hai bộ ngưỡng của B0/B1; “đã khóa” là ngưỡng xác thực của từng nhánh, giữ nguyên khi chấm kiểm thử; AUROC không cần ngưỡng. *Holm:* cột `mcnemar_p_holm_available_*`, hiệu chỉnh 22 phép so MCC (11 phép mỗi bộ dữ liệu) trong từng bộ ngưỡng. *Nguồn:* [sổ phân tích `contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) tại commit bc4b745, các dòng phân vùng `full` và seed 42; sổ lưu Δ theo chiều `arm_b − arm_a`. Cột *Đã xem trước khi đăng ký* ghi các nhánh mà nhóm đã xem MCC và AUROC trên tập kiểm thử trước khi đăng ký OSF. Phép so giữa hai nhánh như vậy là phân tích trên dữ liệu đã có. Bộ ngưỡng hồi cứu được chọn trên tập xác thực sau lần tiếp xúc này. Các dòng SUP-LR ghi bản fit đã đăng ký (nguồn ở trên) và bản fit lại trên kho ví dụ đã làm sạch (`reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`).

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

**Bảng C. Độ nhạy với nhãn ví dụ tại ngưỡng B2 đã khóa.** Khoảng tin cậy tính cho thay đổi ròng theo điểm phần trăm, bằng tỷ lệ thay đổi khi đảo nhãn trừ tỷ lệ thay đổi khi chạy lặp. *Ngưỡng:* ngưỡng xác thực đã khóa của B2, được B2-flip và B2-rep kế thừa; một thay đổi là một dự đoán khác với dự đoán của B2 tại ngưỡng đó. *Nguồn:* [sổ phân tích `sensitivity.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/sensitivity.csv) tại commit bc4b745, các dòng phân vùng `full` và mode `locked_B2`. Tệp `table_C_sensitivity.csv` của kit dùng ngưỡng chung 0,5 nên cho số khác. Chỉ số kiểm thử của B2 đã được xem trước khi đăng ký. Trong 2.732 dự đoán B2-flip trên Devign, 225 dự đoán lấy từ một lượt chạy trước đăng ký mà nhóm đã xem nhãn thô; các dự đoán B2-flip còn lại trên Devign, toàn bộ B2-flip trên ReVeal và B2-rep được tạo sau khi đăng ký.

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


So với bộ cổng trên toàn bộ tập kiểm thử, B2 sửa 400 lỗi và gây thêm 716 lỗi trên Devign. Trên ReVeal, B2 sửa 164 lỗi và gây thêm 875 lỗi. Theo bản đăng ký, mốc so sánh là phân vị 95% của số ca sửa được nhờ bộ dự đoán ngẫu nhiên có cùng tỷ lệ dự đoán dương: 464,0 trên Devign và 173,3 trên ReVeal. Số ca B2 sửa được không vượt mốc này ở cả hai bộ dữ liệu. Trên Devign, phương án luôn đoán âm sửa 764 ca và gây thêm 998 lỗi. Phương án luôn đoán dương sửa 257 ca và gây thêm 713 lỗi. Trên ReVeal, hai cặp số tương ứng là 201/116 và 114/1.843. Nếu biết trước để chọn dự đoán đúng mỗi khi ít nhất một trong hai mô hình đoán đúng, độ chính xác đạt 77,27% trên Devign và 93,36% trên ReVeal, so với 62,63% và 86,15% của bộ cổng.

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

AUROC của LAVE cao hơn PQVE 0,0230 trên Devign và 0,0267 trên ReVeal. MCC tăng tương ứng 0,0613 và 0,0701. Bốn khoảng tin cậy 95% đều nằm trên 0. Để khảo sát riêng các đặc trưng tương tác, chúng tôi so sánh mô hình đầy đủ 149 đặc trưng với phiên bản 47 đặc trưng. Ở pen1, AP trên ReVeal tăng 0,0794 (KTC 95% từ 0,0390 đến 0,1142). Các khoảng tin cậy còn lại của phép so 149 với 47 đều chứa 0. Khi tăng mức phạt tương đối của các đặc trưng tương tác lên 10 lần (pen10), AUROC của mô hình đầy đủ cao hơn bản 47 đặc trưng 0,0143 trên Devign (0,0073 đến 0,0215) và 0,0154 trên ReVeal (0,0062 đến 0,0244). Như vậy, lợi ích đo được của riêng các đặc trưng tương tác phụ thuộc cả chỉ số và mức phạt. Các tập test này từng được sử dụng khi phát triển phương pháp. Mục 4.8 báo cáo phép đánh giá đã đăng ký cho phiên bản rút gọn tám lượt gọi trên dữ liệu mới, và Mục 4.9 fit lại cấu hình đó với điểm của Gemma-4 trên Devign và ReVeal.

### 4.8 Phép kiểm đã đăng ký trên PrimeVul (E1)

Cả 8.848 lượt gọi kiểm thử đều trả điểm hữu hạn. Ở 38 phản hồi B0 và một phản hồi mỗi nhánh B1, B1-full, B2-flip và B2-nolabel, token đầu không phải chữ số, nhưng logit của hai token nhãn vẫn hữu hạn. Validation chọn C = 0,001 cho cả ba mô hình, ngưỡng 0,53 (PQVE34), 0,49 (LAVE45) và 0,48 (LAVE147).

MCC của LAVE147 là 0,0755 và của PQVE34 là 0,0802, chênh −0,0047 (KTC 95% [−0,0478; 0,0376]). Khoảng tin cậy chứa 0 và vượt quá 0,02, nên theo quy tắc đã đăng ký, kết quả là chưa đủ bằng chứng: dữ liệu không cho thấy mức tăng 0,02 đã định, cũng không loại trừ được mức đó, đồng thời vẫn cho phép mức giảm có độ lớn tương tự. Nửa độ rộng khoảng tin cậy là 0,0427, hơn hai lần biên, nên độ chính xác của ước lượng bị hạn chế; chạy lại đúng 553 cặp này không tạo thêm quan sát độc lập. Với bằng chứng này, chưa có cơ sở để dùng LAVE thay cho mô hình có giám sát. Cả ba mô hình chỉ xếp hạng tốt hơn ngẫu nhiên một chút (AUROC 0,560 đến 0,574, Bảng F). Thêm tám điểm LLM vào PQVE (45 − 34) làm AUROC tăng 0,0096 [0,0035; 0,0156] và AP tăng 0,0086 [0,0022; 0,0146], không kèm thay đổi MCC rõ ràng. Thêm 102 tương tác (147 − 45) không tạo chênh lệch MCC, AUROC hay AP nào có khoảng tin cậy loại trừ 0.

Ở cấp cặp, mô hình meta thay đổi theo hai hướng ngược nhau (kết quả phụ, đăng ký ở mức mô tả). LAVE147 phân loại đúng cả hai hàm ở 11,0% số cặp, so với 6,1% của PQVE34 (+4,9 điểm [1,6; 8,1]). Nó chấm hàm lỗi cao hơn bản vá ở 64,6% số cặp, so với 73,2% của PQVE34 (−8,6 điểm [−13,3; −4,2]); với xếp hạng trong cặp, mốc ngẫu nhiên là 50%. Để tham khảo, nhóm tác giả PrimeVul báo cáo tỷ lệ đúng cả cặp 5,14% với GPT-4 two-shot và 12,94% với chain-of-thought trên các cặp kiểm thử của họ (Bảng VIII của bài đó), khác với 553 cặp đã làm sạch của nhóm. Tỷ lệ đúng cả cặp phụ thuộc vào số hàm mà mô hình đoán có lỗi, và ba mô hình đặt ngưỡng rất khác nhau (Mục 4.10): PQVE34 đoán có lỗi 15,4% số hàm kiểm thử, LAVE147 67,9%. Giới hạn tập kiểm thử vào các cặp có đủ đồ thị cho ΔMCC −0,0041 [−0,0479; 0,0399], bỏ các cặp có hàm gần trùng mã huấn luyện cho −0,0205 [−0,0638; 0,0222] (Phụ lục F). Hai phân tích độ nhạy đã đăng ký mang tính mô tả (kết quả phụ). Fit lại LAVE147 với mức phạt tương tác 10 (C = 0,001, ngưỡng 0,49) cho ΔMCC +0,0254 [−0,0135; 0,0637] và ΔAUROC +0,0147 [0,0076; 0,0221] so với PQVE34; dùng chung ngưỡng 0,53 của PQVE34 cho mọi mô hình cho ΔMCC +0,0113 [−0,0296; 0,0528]; ở ngưỡng chung này LAVE147 đoán có lỗi 19,3% số hàm và vẫn phân loại đúng cả hai hàm của một cặp thường xuyên hơn (+4,2 điểm [1,4; 6,9]) ([nguồn](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/0c71f82/docs/osf/e1_sensitivity_20261213/e1_sensitivity_metrics.csv)). Cả hai khoảng MCC vẫn chứa 0 và 0,02. Như vậy, mức tăng MCC ở Bảng E (+0,0613 và +0,0701 với 14 lượt gọi trên Devign và ReVeal, là các tập kiểm thử đã được xem khi phát triển) không lặp lại trên dữ liệu mới với cấu hình tám lượt gọi. Số lượt gọi ít hơn không giải thích được điều này. Một phép so cầu nối mô tả trên tập kiểm thử Devign và ReVeal, dùng cùng đặc trưng SUP, mức phạt và quy tắc chọn ngưỡng cho cả hai cấu hình, cho ΔMCC (14 − 8 lượt) là −0,0013 [−0,0120; 0,0084] và +0,0041 [0,0000; 0,0092], và LAVE147 tám lượt vẫn hơn PQVE34 +0,0612 [0,0278; 0,0942] và +0,0696 [0,0196; 0,1170] ([nguồn](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/bridge_14v8_20261213/exact_frozen8/bridge_14v8_test.csv)). Mục 4.10 mở rộng phép so cầu nối này sang các mô hình không có tương tác và áp các mô hình Devign, ReVeal lên PrimeVul.

**Bảng F. E1 trên tập kiểm thử PrimeVul (1.106 hàm, 553 cặp, 541 commit).** MCC và tỷ lệ đúng cả cặp dùng ngưỡng riêng chọn trên validation của từng mô hình. Xếp hạng trong cặp tính hòa là một nửa. Khoảng tin cậy là phân vị 95% của bootstrap cụm ghép cặp theo commit (5.000 lần, seed 20261117); chỉ dòng MCC của LAVE147 − PQVE34 là kết cục chính đã đăng ký. *Nguồn:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `all`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Đúng cả cặp | Xếp hạng trong cặp |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0802 [0,0532; 0,1092] | 0,5596 [0,5497; 0,5709] | 0,5588 [0,5485; 0,5741] | 0,0615 [0,0417; 0,0826] | 0,7315 [0,6956; 0,7676] |
| LAVE45 | 0,0961 [0,0692; 0,1257] | 0,5692 [0,5578; 0,5822] | 0,5675 [0,5549; 0,5844] | 0,1067 [0,0820; 0,1341] | 0,6926 [0,6545; 0,7315] |
| LAVE147 | 0,0755 [0,0417; 0,1093] | 0,5741 [0,5565; 0,5920] | 0,5640 [0,5464; 0,5872] | 0,1103 [0,0848; 0,1369] | 0,6456 [0,6047; 0,6853] |
| LAVE147 − PQVE34 | −0,0047 [−0,0478; +0,0376] | +0,0145 [−0,0013; +0,0295] | +0,0052 [−0,0137; +0,0246] | +0,0488 [+0,0164; +0,0806] | −0,0859 [−0,1325; −0,0415] |
| LAVE147 − LAVE45 | −0,0206 [−0,0579; +0,0169] | +0,0049 [−0,0093; +0,0185] | −0,0035 [−0,0210; +0,0158] | +0,0036 [−0,0251; +0,0325] | −0,0470 [−0,0909; −0,0036] |
| LAVE45 − PQVE34 | +0,0159 [−0,0235; +0,0553] | +0,0096 [+0,0035; +0,0156] | +0,0086 [+0,0022; +0,0146] | +0,0452 [+0,0127; +0,0785] | −0,0389 [−0,0744; −0,0036] |

### 4.9 Họ mô hình thứ hai trên Devign và ReVeal (E2)

Cả 85.094 lượt gọi Gemma đều trả chữ số với logit hữu hạn. Ngưỡng validation là 0,03 (B0) và 0,97 (B2) trên Devign, 0,99 và 0,61 trên ReVeal. Các mô hình meta fit lại dùng ngưỡng 0,45 (LAVE147) và 0,46 (PQVE34) trên Devign, 0,16 cho cả hai trên ReVeal. Bảng G liệt kê sáu phép so đã đăng ký. Không phép so nào đạt quy tắc quyết định, và mọi p-value sau hiệu chỉnh Holm đều bằng 1; điều này không có nghĩa các tác động bằng 0, như khoảng tin cậy của E2a cho thấy.

*E2a.* Khác với Qwen (Mục 4.1), Gemma xếp hạng hàm có lỗ hổng tốt hơn khi dùng prompt đầy đủ so với prompt chỉ có mã nguồn. ΔAUROC là +0,0226 [0,0101; 0,0349] trên Devign và +0,0487 [0,0245; 0,0728] trên ReVeal; khoảng của ReVeal nằm hoàn toàn trên biên 0,02. ΔMCC tại ngưỡng validation là +0,0199 [−0,0100; 0,0502] và +0,0095 [−0,0269; 0,0471]. Vì vậy giả thuyết đã đăng ký rằng cả hai chênh lệch đều dưới biên không được ủng hộ. AUROC theo từng nhánh (Bảng H, mô tả) tăng chủ yếu khi thêm ví dụ truy hồi có nhãn (B2 − B1, Mục 4.10). Thêm đồ thị không có tác động nhất quán: B1-full − B0 là −0,0109 [−0,0188; −0,0030] trên Devign và +0,0151 [0,0005; 0,0290] trên ReVeal.

*E2b.* Chỉ đảo nhãn của ví dụ làm đổi 9,22% dự đoán trên Devign và 12,53% trên ReVeal tại ngưỡng B2 đã khóa, còn chạy lặp cùng prompt không đổi dự đoán nào. Khoảng tin cậy của độ nhạy ròng nằm trên 0 nhưng dưới mốc 15 điểm phần trăm đã đăng ký. Như vậy Gemma cũng phản ứng với nhãn của ví dụ như Qwen, nhưng trên Devign chỉ bằng khoảng một nửa (Qwen: 20,28 điểm), và phần lớn theo chiều ngược lại (Mục 4.10). Khi nhãn bị đảo, AUROC giảm còn 0,5447 trên Devign và 0,5393 trên ReVeal, thấp hơn prompt chỉ có mã nguồn.

*E2c.* LAVE147 và PQVE34 fit lại trên điểm validation của Gemma chênh MCC +0,0094 [−0,0163; 0,0347] trên Devign và −0,0122 [−0,0511; 0,0268] trên ReVeal. Cả hai khoảng chứa 0 và 0,02, nên phép so chưa đủ bằng chứng trên cả hai bộ dữ liệu. Các số này là của lần fit đã sửa (Mục 3.6); lần chạy đầu cho +0,0094 [−0,0163; 0,0349] trên Devign và cùng giá trị trên ReVeal. Chênh lệch AUROC là −0,0035 và +0,0110, cả hai khoảng đều chứa 0 (Bảng H). Với điểm Gemma trên Devign và ReVeal, cũng như với điểm Qwen trên PrimeVul, mô hình meta không lặp lại mức tăng của Bảng E thăm dò.

**Bảng G. Các phép so E2 đã đăng ký với Gemma-4-26B-A4B-it.** E2a gộp hai p-value một phía bằng giá trị lớn hơn, nên hai dòng dùng chung một p-value. Đổi ròng đảo nhãn − lặp tính bằng điểm phần trăm. p-value là xấp xỉ bootstrap cụm một phía quy tâm về giả thuyết không; Holm hiệu chỉnh sáu phép so. Khoảng tin cậy dùng 5.000 lần lấy mẫu theo commit (Devign, 2.068 cụm) và theo tệp nguồn (ReVeal, 646 cụm). *Nguồn:* [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/7a6e541/docs/osf/e2_test_results_20261213/table_E2.csv) cho E2a và E2b; [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/table_E2.csv) của lần fit đã sửa cho E2c.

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

**Bảng H. Chỉ số kiểm thử mô tả của Gemma.** AUROC của từng nhánh prompt, và AUROC, AP, MCC của các mô hình meta fit lại tại ngưỡng đã khóa. Khoảng tin cậy là phân vị 95% của bootstrap cụm (5.000 lần) và không thuộc họ kiểm định đã đăng ký; ước lượng MCC trùng với số dùng cho Bảng G. B2-rep trùng khít B2. *Nguồn:* [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/c33414c/docs/osf/e2_test_results_20261213/descriptive/e2_descriptive_test.csv) cho các nhánh prompt; [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/e2_descriptive_test.csv) của lần fit đã sửa cho các mô hình meta.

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
| AP PQVE34 | 0,6850 [0,6491; 0,7208] | 0,3369 [0,2798; 0,4030] |
| AP LAVE147 | 0,6768 [0,6402; 0,7125] | 0,3573 [0,2947; 0,4299] |
| MCC PQVE34 | 0,2820 [0,2390; 0,3242] | 0,3368 [0,2740; 0,3974] |
| MCC LAVE147 | 0,2913 [0,2468; 0,3355] | 0,3245 [0,2578; 0,3873] |
| ΔAUROC (LAVE147 − PQVE34) | −0,0035 [−0,0120; +0,0051] | +0,0110 [−0,0066; +0,0321] |
| ΔAP (LAVE147 − PQVE34) | −0,0082 [−0,0217; +0,0064] | +0,0204 [−0,0174; +0,0631] |

### 4.10 Các phân tích thăm dò sau kết quả đã đăng ký

Các phân tích trong mục này được quy định trong một tệp quy tắc commit trước khi từng phân tích đọc nhãn kiểm thử, nhưng sau khi đã biết kết quả E1 và E2 đã đăng ký. Chúng là phân tích thăm dò và mô tả: không phân tích nào thay đổi ước lượng, khoảng tin cậy hay quyết định đã đăng ký. KTC là phân vị 95% của bootstrap theo cụm (5.000 lượt, seed 20261117) và chưa hiệu chỉnh đa kiểm định. *Nguồn:* `docs/osf/cpu_analyses_20261214/` trong repo LAVE, quy tắc trong `RULES.md`.

**Thành phần nào làm đổi xếp hạng (Devign và ReVeal).** Bảng I tách chênh lệch của prompt đầy đủ thành bước thêm đồ thị và bước thêm ví dụ cho cả hai cấu hình, trên cùng prompt và cùng hàm kiểm thử. Hai cấu hình khác nhau chủ yếu ở bước thêm ví dụ. Trong cấu hình Gemma, B2 còn cao hơn B2-rand (+0,0303 [0,0205; 0,0406] và +0,0365 [0,0184; 0,0554]), B2-nolabel (+0,0246 và +0,0159, cận dưới trên ReVeal 0,0013) và B2-labelonly (+0,0185 và +0,0253); trong cấu hình Qwen, chỉ B2 − B2-labelonly trên ReVeal loại trừ 0, và theo chiều âm (−0,0344 [−0,0588; −0,0103]). Khi nhãn bị đảo, ước lượng điểm của AUROC thấp hơn prompt chỉ có mã nguồn ở cả hai cấu hình, và hai trong bốn khoảng tin cậy loại trừ 0 (B2-flip − B0: Qwen −0,0165 [−0,0339; 0,0010] và −0,0479 [−0,0777; −0,0194]; Gemma −0,0223 [−0,0340; −0,0106] và −0,0192 [−0,0418; 0,0033]). Hai cấu hình nhận prompt, ví dụ truy hồi và cách cắt giống hệt nhau ở mọi nhánh (mã băm prompt trùng ở mọi ID).

**Bảng I. ΔAUROC theo từng bước của prompt trên tập kiểm thử Devign và ReVeal.** Chênh lệch giữa hai cấu hình gộp khác biệt về mô hình, chỉ dẫn hệ thống và runtime (Mục 3.6).

| Bộ dữ liệu | Bước | Qwen | Gemma | Gemma − Qwen |
|---|---|---:|---:|---:|
| Devign | Đồ thị (B1 − B0) | −0,0070 [−0,0197; 0,0057] | −0,0076 [−0,0159; 0,0005] | −0,0006 [−0,0149; 0,0137] |
| Devign | Ví dụ (B2 − B1) | −0,0030 [−0,0186; 0,0122] | +0,0302 [0,0210; 0,0399] | +0,0332 [0,0158; 0,0508] |
| Devign | Toàn bộ (B2 − B0) | −0,0100 [−0,0280; 0,0078] | +0,0226 [0,0101; 0,0349] | +0,0326 [0,0115; 0,0535] |
| ReVeal | Đồ thị (B1 − B0) | +0,0101 [−0,0092; 0,0287] | +0,0117 [−0,0035; 0,0264] | +0,0016 [−0,0171; 0,0201] |
| ReVeal | Ví dụ (B2 − B1) | −0,0179 [−0,0400; 0,0041] | +0,0370 [0,0186; 0,0560] | +0,0549 [0,0283; 0,0817] |
| ReVeal | Toàn bộ (B2 − B0) | −0,0079 [−0,0357; 0,0183] | +0,0487 [0,0245; 0,0728] | +0,0565 [0,0265; 0,0877] |

**Chiều thay đổi khi đảo nhãn.** Bảng J đếm, trong các dự đoán bị đổi khi chỉ đảo nhãn ví dụ, số dự đoán chuyển theo nhãn mới và số chuyển ngược nhãn mới. Cấu hình Qwen chủ yếu chuyển ngược nhãn mới, còn cấu hình Gemma chủ yếu chuyển theo nhãn mới, rõ nhất trên ReVeal. Chạy lặp B2 không đổi dự đoán nào ở cả hai cấu hình. Trên PrimeVul, các nhánh prompt của Qwen không có ngưỡng khóa, nên chúng tôi đếm ở 0,5 và không có lượt chạy lặp. Riêng nhãn của ví dụ truy hồi, dùng làm dự đoán mà không gọi mô hình (với điểm nhị phân, AUROC bằng độ chính xác cân bằng), cho AUROC 0,548 trên Devign, 0,546 trên ReVeal và 0,542 trên PrimeVul, so với 0,530, 0,566 và 0,495 của Qwen B2 và 0,590, 0,607 của Gemma B2. Các số đếm này mô tả cách hai cấu hình phản ứng với nhãn; chúng không xác định cơ chế.

**Bảng J. Dự đoán thay đổi khi đảo nhãn ví dụ.**

| Bộ dữ liệu | Cấu hình (ngưỡng) | Số đổi / n | Theo nhãn mới | Ngược nhãn mới |
|---|---|---:|---:|---:|
| Devign | Qwen (đã khóa) | 554 / 2.732 | 40 | 514 |
| ReVeal | Qwen (đã khóa) | 243 / 2.274 | 56 | 187 |
| PrimeVul | Qwen (0,5) | 174 / 1.106 | 7 | 167 |
| Devign | Gemma (đã khóa) | 252 / 2.732 | 160 | 92 |
| ReVeal | Gemma (đã khóa) | 285 / 2.274 | 259 | 26 |

Các ngưỡng khóa của Gemma nằm xa 0,5 (0,03 và 0,97 trên Devign, 0,99 và 0,61 trên ReVeal), nhưng tỷ lệ dự đoán dương tại các ngưỡng này chỉ khác tỷ lệ tại 0,5 từ 0,01 đến 0,07, cho thấy phần lớn điểm của Gemma nằm sát 0 hoặc 1.

**Các nhánh prompt Qwen trên PrimeVul.** Ở cấp hàm, tám nhánh Qwen có AUROC từ 0,495 (B2) đến 0,530 (B2-labelonly). B2 xếp hạng thấp hơn B0 (−0,016 [−0,029; −0,003]), B1, B2-rand, B2-nolabel và B2-labelonly, với khoảng tin cậy loại trừ 0. B3 là phân tích tùy chọn trong kế hoạch E1 và không được chạy trên PrimeVul.

**Trạng thái cặp trong E1.** Tại một ngưỡng, mỗi cặp PrimeVul ở một trong bốn trạng thái: đúng cả hai (C), sai cả hai (R), cùng đoán có lỗi (P) hoặc cùng đoán không lỗi (N). Ở ngưỡng riêng, PQVE34 có 34 / 2 / 67 / 450 cặp ở các trạng thái này, LAVE147 có 61 / 22 / 334 / 136. Phần lớn thay đổi từ PQVE34 sang LAVE147 là chuyển từ N sang P (241 trong 450 cặp N), là hệ quả của tỷ lệ dự đoán dương khác nhau (15,4% và 67,9%). Số cặp nằm cùng phía ngưỡng giảm từ 517 xuống 470, và cả C lẫn R đều tăng. Xếp hạng trong cặp bằng tỷ lệ cặp C cộng phần điểm xếp hạng từ các cặp cùng phía (cặp R luôn được 0): 0,0615 + 0,6700 với PQVE34 và 0,1103 + 0,5353 với LAVE147. Phần giảm của xếp hạng trong cặp vì vậy đến từ các cặp cùng phía (−13,5 điểm [−18,6; −8,2] ở phần điểm này), lớn hơn phần tăng của cặp C. Nhiều cặp nằm hai phía ngưỡng hơn không có nghĩa hai điểm trong cặp cách xa nhau: trung vị chênh lệch tuyệt đối giữa hai điểm trong một cặp là 0,0039 với PQVE34 và 0,0102 với LAVE147.

**Độ dài hàm (B4).** Trên các cặp validation, hàm lỗi ngắn hơn bản vá ở 455 trong 551 cặp, nên trước khi đọc nhãn kiểm thử chúng tôi khóa luật "xếp hàm ngắn hơn là hàm có lỗi". Trên các cặp kiểm thử, luật này đạt xếp hạng trong cặp 0,852, cao hơn PQVE34 (0,731), LAVE45 (0,693) và LAVE147 (0,646). Bảng K tách xếp hạng trong cặp theo chênh lệch độ dài. Mọi mô hình xếp đúng tốt hơn hẳn khi bản vá dài hơn; khi bản vá ngắn hơn, khoảng tin cậy của chúng chứa 0,5. Luật độ dài được 1, 0 và 0,5 ở ba nhóm do chính cách chia nhóm. Chiều phụ thuộc này khác với chiều mà Bian và cộng sự báo cáo cho các bộ phát hiện tinh chỉnh, vốn có xu hướng xếp bản vá dài hơn lên trên hàm lỗi; ở cả hai trường hợp, xếp hạng cấp cặp trên PrimeVul phụ thuộc mạnh vào chênh lệch độ dài trong cặp.

**Bảng K. Xếp hạng trong cặp theo chênh lệch độ dài trên tập kiểm thử PrimeVul.** Độ dài là số token của hàm sau khi bỏ khoảng trắng đầu cuối. 60 cặp có ít nhất một hàm bị cắt ở 3.000 token.

| Nhóm | Số cặp | PQVE34 | LAVE147 | LAVE147 − PQVE34 |
|---|---:|---:|---:|---:|
| Bản vá dài hơn | 455 | 0,791 [0,754; 0,828] | 0,677 [0,635; 0,720] | −0,114 [−0,164; −0,064] |
| Bản vá ngắn hơn | 66 | 0,439 [0,318; 0,559] | 0,530 [0,409; 0,652] | +0,091 [−0,031; 0,215] |
| Bằng nhau | 32 | 0,484 [0,313; 0,656] | 0,438 [0,281; 0,594] | −0,047 [−0,281; 0,188] |
| Có hàm bị cắt | 60 | 0,658 [0,533; 0,775] | 0,650 [0,517; 0,767] | −0,008 [−0,183; 0,158] |
| Không bị cắt | 493 | 0,740 [0,701; 0,778] | 0,645 [0,603; 0,688] | −0,095 [−0,142; −0,047] |

**Chuyển mô hình Devign và ReVeal sang PrimeVul (A5).** Chúng tôi áp các mô hình PQVE34 và LAVE147 fit trên Devign hoặc ReVeal, giữ chuẩn hóa và ngưỡng của bộ nguồn, lên các hàm kiểm thử PrimeVul mà không fit lại. Trước khi đọc nhãn PrimeVul, chúng tôi kiểm tra đường ống dựng lại tái tạo AUROC kiểm thử Devign và ReVeal của các mô hình nguồn tới 10⁻¹². Các mô hình được chuyển xếp hạng hàm PrimeVul ở mức ngẫu nhiên hoặc thấp hơn (AUROC 0,454 đến 0,499; xếp hạng trong cặp 0,316 đến 0,529), và mọi khoảng tin cậy của hiệu (chuyển − fit trên PrimeVul) về AUROC, MCC và xếp hạng trong cặp đều nằm dưới 0. Ngưỡng của bộ nguồn cho tỷ lệ dự đoán dương từ 0,19 đến 0,93. Có ba điểm khác với câu chữ đã đăng ký: embedding CodeT5 của PrimeVul được tính lại với cùng checkpoint; khối LLM của LAVE147 dùng tám điểm Qwen E1 trên PrimeVul, nên LAVE147 không được chuyển nguyên trạng; và LAVE45 không có trọng số từ trước đăng ký nên không được chuyển.

**Tương tác và số lượt gọi (A1).** Chúng tôi thêm các mô hình không có đặc trưng tương tác (LAVE47 với 14 lượt gọi và LAVE45 với tám lượt) vào phép so cầu nối ở Mục 4.8, sau khi kiểm tra cả 18 dòng cầu nối sẵn có của mỗi bộ được tái tạo đúng. Khi giữ nguyên các thành phần khác, 47 − 45 không khác nhau về AUROC ở cả hai bộ (+0,001 [−0,001; 0,002] và +0,002 [−0,007; 0,011]); trên ReVeal, bản 14 lượt có MCC (−0,030 [−0,058; −0,003]) và AP (−0,015 [−0,027; −0,003]) thấp hơn. Tương tác làm tăng AP trên ReVeal (149 − 47: +0,080 [0,039; 0,115]; 147 − 45: +0,064 [0,024; 0,101]) và để các khoảng trên Devign quanh 0. Các mức phạt được chọn (0,01 hoặc 0,05) không nằm ở biên lưới. Phép so cầu nối này chỉ kiểm một phần lý do Bảng E khác E1 và E2, vì các cấu hình đó còn khác nhau ở tập đặc trưng và dữ liệu.

**Trùng dự án (A4).** Với siêu dữ liệu hiện có, 17 cặp kiểm thử PrimeVul (Chromium 7, QEMU 7, FFmpeg 3) thuộc các dự án cũng có trong Devign hoặc ReVeal, và 536 cặp không phân loại được, chủ yếu vì phần Debian của ReVeal không ghi tên gói. Nhóm trùng quá nhỏ để so sánh (MCC 0,063 với PQVE34 và 0,000 với LAVE147; xếp hạng trong cặp LAVE147 − PQVE34 −0,118 [−0,353; 0,118]); ở nhóm không phân loại được, MCC là 0,081 và 0,078. Trùng dự án khác với trùng mã, vốn đã bị loại ở bước làm sạch (không cặp test nào có bản gần trùng trong Devign hoặc ReVeal), và khác với việc dự án có trong tập train của chính PrimeVul (443 trong 553 cặp). Một thành viên đã kiểm 20 dòng chọn ngẫu nhiên của bảng ánh xạ và không thấy lỗi. Kết quả chính dùng đủ 553 cặp.

## 5. Thảo luận

B2 dự đoán có lỗ hổng thường xuyên hơn B1 tại ngưỡng chung, dù các khoảng tin cậy ghép cặp của ΔAUROC đều chứa 0. Khi đảo nhãn ví dụ, các dự đoán cũng thay đổi dù mã mục tiêu và mã ví dụ giữ nguyên. Báo cáo AUROC cùng MCC hoặc F1 giúp phân biệt thay đổi về thứ hạng với thay đổi ở một ngưỡng cụ thể.

Người chấm ưu tiên các ví dụ truy hồi vì mã và chức năng tương đồng. Trên toàn bộ tập kiểm thử, khoảng tin cậy AUROC loại trừ mức cải thiện đã đặt ra so với ví dụ ngẫu nhiên. Một đợt chấm lớn hơn có nhãn về cơ chế gây lỗ hổng có thể kiểm tra liệu kiểu liên quan đó có cung cấp thêm thông tin so với sự tương đồng của mã.

SUP-LR là mốc để đánh giá bộ dự đoán chỉ dùng prompt. Vị trí thực tế của nó khác prompt ở hai điểm. Nó cần tập huấn luyện có nhãn của bộ dữ liệu, điều mà prompt zero-shot hay one-shot không cần, và khi đã fit thì chỉ tốn một lượt tính embedding cho mỗi hàm, trong khi LAVE cần tám đến mười bốn lượt gọi một mô hình 26 đến 30 tỷ tham số cho mỗi hàm. Trên Devign và ReVeal, nơi có nhãn huấn luyện, SUP-LR đạt AUROC 0,6559 và 0,7709, so với 0,5305 và 0,5662 của Qwen B2 và 0,5896 và 0,6071 của Gemma B2. Lợi thế của prompt sẽ nằm ở các bối cảnh không có dữ liệu huấn luyện có nhãn; phân tích chuyển giao (Mục 4.10) cho thấy các mô hình có giám sát cũng không chuyển được từ Devign và ReVeal sang PrimeVul. Phép so hai mô hình kết hợp ở ngưỡng chung kiểm tra điểm LLM có bổ sung thông tin sau khi mô hình đã dùng các đặc trưng nền hay không. Kết quả định tuyến cho thấy muốn gọi B2 có chọn lọc, cần nhận ra trước những trường hợp B2 có khả năng sửa đúng. Oracle ước lượng mức có thể đạt nếu biết trước các ca đó.

Phần mở rộng đã đăng ký làm rõ hai cách đọc thăm dò. Trên PrimeVul, mô hình meta tám lượt gọi không lặp lại mức tăng MCC của Bảng E. Điểm của nó xếp hạng gần mức ngẫu nhiên, và nó tách hai hàm trong một cặp kém hơn mô hình có giám sát, dù phân loại đúng cả hai hàm thường xuyên hơn. Bảng E đến từ các tập kiểm thử đã được xem khi phát triển và từ 14 lượt gọi cho mỗi hàm, nên ước lượng trên PrimeVul phản ánh trực tiếp hơn phần phương pháp bổ sung được trên dữ liệu mới, trong phạm vi khoảng tin cậy rộng của nó. Với tám lượt gọi, mô hình meta đạt mức tăng gần bằng 14 lượt trên chính các tập phát triển đó, nên khoảng cách đến từ dữ liệu mới chứ không phải từ số lượt gọi. Kết quả Gemma cho thấy ví dụ có nhãn có giúp xếp hạng hay không tùy thuộc mô hình: cùng các prompt không làm đổi AUROC của Qwen lại cải thiện AUROC của Gemma, rõ nhất trên ReVeal. Cả hai mô hình đều đổi dự đoán khi chỉ đảo nhãn ví dụ và không đổi khi chạy lặp prompt, nên độ nhạy với nhãn của ví dụ xuất hiện ở cả hai cấu hình, dù độ lớn và chiều khác nhau: Qwen chủ yếu chuyển ngược nhãn bị đảo, còn Gemma chủ yếu chuyển theo. Thay đổi theo chiều nào cũng có thể để AUROC giữ nguyên, nên riêng số dự đoán bị đổi không cho biết một thành phần prompt có giúp hay không. Trên PrimeVul, luật độ dài đơn giản xếp hạng cặp tốt hơn mọi mô hình đã fit, và mọi mô hình chỉ xếp đúng tốt khi bản vá dài hơn hàm lỗi. Vì vậy, kết quả cấp cặp trên bộ dữ liệu này cần được đọc cùng chênh lệch độ dài trong từng cặp.

## 6. Các đe dọa đến tính hợp lệ

**Tính hợp lệ nội tại.** Nhóm đã xem kết quả kiểm thử trước khi đăng ký. Việc hiệu chỉnh hồi cứu B0/B1 làm đổi kết quả phụ thuộc ngưỡng, nhất là trên Devign. B2-rand trên ReVeal ở seed 42 và 43 gộp dữ liệu từ hai cấu hình môi trường chạy. Seed 44 lặp phép so với một cấu hình duy nhất. Trình dựng prompt cho lượt kiểm thử B1-full được sửa sau khi đã tiếp xúc tập kiểm thử. Lượt chạy đã sửa khớp với các prompt xác thực, nhưng quyết định chạy lại được đưa ra khi đã thấy kết quả kiểm thử, nên phép so ngân sách đồ thị chỉ ở mức mô tả.

**Tính hợp lệ của phép đo.** Nhãn ở cấp hàm có thể sai hoặc bỏ sót ngữ cảnh từ các hàm khác. Phép lọc trùng lặp xử lý các trường hợp chồng lặp với tập huấn luyện đã nhận diện được. Tỷ lệ dự đoán dương tại ngưỡng chung cho biết mô hình gán nhãn có lỗ hổng thường xuyên đến mức nào. Chấm thăm dò 30 ca chủ yếu phản ánh sự tương đồng về chức năng. Độ liên quan về cơ chế và nhiễu nhãn cần một đợt rà soát lớn hơn.

**Tính hợp lệ bên ngoài và thống kê.** Chúng tôi đánh giá một checkpoint trọng số mở đã lượng tử hóa, hai bộ dữ liệu và một ngân sách prompt. Nghiên cứu GPT-4 gốc dùng mẫu đánh giá khác. Phép so đồ thị trên ReVeal vẫn cho phép mức tăng AUROC đã định. Phụ lục D trình bày riêng các lượt API cũ vì cùng một prompt có thể cho kết quả khác nhau và nhà cung cấp từng trả phản hồi rỗng. Các kết quả B3, B1-H2 và chấm mù chỉ mô tả các cấu hình và mẫu thăm dò đã nêu.

**Phần mở rộng đã đăng ký.** E1 dùng một mô hình và một ngân sách prompt, và quy tắc quyết định chỉ xét một điểm hoạt động; khoảng tin cậy rộng vẫn cho phép cả mức tăng 0,02 lẫn mức giảm tương tự. Joern không sinh được đồ thị cho 56 hàm kiểm thử PrimeVul; tập con có đủ đồ thị cho cùng kết luận. E2 dùng lại các hàm kiểm thử mà nhóm đã thấy chỉ số Gemma-4 từ một lượt chạy API thuê ngoài trước đó, và AUROC theo nhánh cùng chênh lệch AUROC, AP của mô hình meta chỉ ở mức mô tả. Ở cả hai phần, nhóm đã đổi cách kiểm định danh môi trường chạy, và ở E2 nhóm phải xử lý các phiên đám mây trùng; các thay đổi này được nộp lên OSF trước khi có kết quả kiểm thử tương ứng, và không điểm nào được phân tích đến từ phiên trùng. Ở E1, mã băm điểm kiểm thử được commit một phút sau khi ghép nhãn (Bảng T); mô hình và ngưỡng đã khóa khiến điểm không phụ thuộc vào nhãn, nhưng chúng tôi không có bản ghi sớm hơn của chính các điểm này. Cả ba mô hình E1 đều chọn mức phạt nhỏ nhất của lưới. Các phân tích thăm dò ở Mục 4.10 được quy định trước khi đọc nhãn mà chúng dùng, nhưng sau kết quả đã đăng ký; trong phân tích trùng dự án, một thành viên kiểm 20 dòng mẫu của bảng ánh xạ sau khi phân tích thay vì trước như kế hoạch, và không thấy lỗi nào.

## 7. Kết luận

Với Qwen3-Coder-30B-A3B-Instruct lượng tử hóa trên Devign và ReVeal, việc thêm đồ thị chương trình và ví dụ truy hồi vào prompt chỉ có mã nguồn không cải thiện xếp hạng tới biên 0,02 AUROC; khoảng tin cậy ghép cặp loại trừ mức tăng này trên cả hai tập kiểm thử. Cùng mô hình đó đổi khoảng một phần năm dự đoán trên Devign và một phần mười trên ReVeal khi chỉ đảo nhãn của ví dụ, và không đổi dự đoán nào khi chạy lặp prompt. Như vậy, prompt đầy đủ làm thay đổi quyết định theo nhãn của ví dụ mà không kèm mức tăng tương ứng về khả năng phân biệt. Kết luận về MCC trên Devign phụ thuộc vào bộ ngưỡng. Bộ phân loại có giám sát trên biểu diễn đóng băng vẫn vượt xa, và thêm điểm prompt vào mô hình meta có giám sát không đạt mức tăng 0,02 MCC tại ngưỡng chung. Các kết luận này chỉ áp dụng cho một checkpoint, một cách dựng prompt và hai bộ dữ liệu mà nhóm đã xem chỉ số kiểm thử B0–B2 trước khi đăng ký. Một nghiên cứu đăng ký riêng đã kiểm tra thêm các kết luận này. Trên 1.106 hàm PrimeVul không dùng khi phát triển, mô hình meta tám lượt gọi kết hợp điểm prompt với đặc trưng có giám sát không cho chênh lệch MCC rõ ràng so với riêng mô hình có giám sát (−0,0047 [−0,0478; 0,0376]). Với Gemma-4 trên Devign và ReVeal, prompt đầy đủ có cải thiện xếp hạng, đảo nhãn làm đổi khoảng một phần mười dự đoán, và mô hình meta vẫn không cho chênh lệch rõ ràng. Như vậy, việc đồ thị và ví dụ có giúp hay không phụ thuộc vào cấu hình mô hình, và mức tăng thăm dò của mô hình meta không đứng vững ở cả hai phép kiểm đã đăng ký. Các phân tích thăm dò cho thấy thêm rằng hai cấu hình phản ứng với nhãn bị đảo theo hai chiều ngược nhau, và trên PrimeVul, luật chọn hàm ngắn hơn xếp hạng cặp tốt hơn mọi mô hình đã fit. Giao thức và artifact phân tích có tại [đăng ký OSF](https://osf.io/hpwyc/) (DOI 10.17605/OSF.IO/HPWYC) và [repo của dự án](https://github.com/kazunguyen/GRACE-summary); phần mở rộng được đăng ký là [OSF 5fb7r](https://osf.io/5fb7r) (DOI 10.17605/OSF.IO/5FB7R), với đầu vào, trọng số và kết quả đã khóa trong [repo LAVE](https://github.com/HuuHieu03/lave-vulnerability-detection).

## Tài liệu tham khảo

1. Lu, G., Ju, X., Chen, X., Pei, W., và Cai, Z. (2024). GRACE: Empowering LLM-based software vulnerability detection with graph structure and in-context learning. *Journal of Systems and Software*, 212, 112031. [DOI](https://doi.org/10.1016/j.jss.2024.112031)
2. Zhou, Y., Liu, S., Siow, J., Du, X., và Liu, Y. (2019). Devign: Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks. *NeurIPS*. [Bài báo](https://arxiv.org/abs/1909.03496)
3. Chakraborty, S., Krishna, R., Ding, Y., và Ray, B. (2022). Deep Learning Based Vulnerability Detection: Are We There Yet? *IEEE Transactions on Software Engineering*. [Bài báo](https://arxiv.org/abs/2009.07235)
4. Wang, Y., Wang, W., Joty, S., và Hoi, S. C. H. (2021). CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models for Code Understanding and Generation. *EMNLP*. [Bài báo](https://aclanthology.org/2021.emnlp-main.685/)
5. Min, S., và cộng sự. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? *EMNLP*. [Bài báo](https://aclanthology.org/2022.emnlp-main.759/)
6. Ding, Y., và cộng sự. (2024). Vulnerability Detection with Code Language Models: How Far Are We? [Bản thảo](https://arxiv.org/abs/2403.18624)
7. Kaniewski, S., Krämer, T., Bächle, J., Enzweiler, M., Menth, M., và Heer, T. (2026). Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection. [Bản thảo](https://arxiv.org/abs/2609.37669)
8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., và Ma, T. (2023). Larger language models do in-context learning differently. [Bản tiền in](https://arxiv.org/abs/2303.03846)
9. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
10. Google DeepMind (2026). Gemma 4 model card, gemma-4-26B-A4B-it. [Model card](https://huggingface.co/google/gemma-4-26B-A4B-it), Apache-2.0, truy cập ngày 13/12/2026.
11. Stoltman, A., Tang, J., và Cai, H. (2026). Representation Matters: An Empirical Study of Program Representations for LLM Vulnerability Reasoning. [Bản thảo](https://arxiv.org/abs/2606.25356)
12. Cichoń, M., và Dmitruk, B. (2026). A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks. NeurIPS 2026 Workshop. [Bản thảo](https://arxiv.org/abs/2609.32890)
13. Bian, Y., Li, S., Wang, H., Chen, Y., Yang, Z., và Cui, Z. (2026). Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection. [Bản thảo](https://arxiv.org/abs/2611.24489)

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

*Mốc ngẫu nhiên là trung bình của 20 lượt chọn cùng ngân sách. Số ca sửa đúng và gây thêm lỗi được tính bằng cách so dự đoán sau định tuyến với dự đoán ban đầu của bộ cổng.*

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

## Phụ lục F. Các tập con của E1

**Bảng F-S1. Các cặp mà cả hai hàm đều có đồ thị thuộc tính mã (1.048 hàm, 524 cặp, 514 commit).** Cùng mô hình, ngưỡng và bootstrap như Bảng F. *Nguồn:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `complete_cpg`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Đúng cả cặp | Xếp hạng trong cặp |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0820 [0,0542; 0,1119] | 0,5603 [0,5500; 0,5717] | 0,5587 [0,5483; 0,5748] | 0,0630 [0,0423; 0,0846] | 0,7281 [0,6897; 0,7662] |
| LAVE45 | 0,0916 [0,0639; 0,1218] | 0,5701 [0,5580; 0,5833] | 0,5677 [0,5550; 0,5846] | 0,1031 [0,0776; 0,1300] | 0,6851 [0,6449; 0,7243] |
| LAVE147 | 0,0779 [0,0427; 0,1132] | 0,5746 [0,5568; 0,5934] | 0,5674 [0,5497; 0,5902] | 0,1145 [0,0878; 0,1412] | 0,6412 [0,6004; 0,6825] |
| LAVE147 − PQVE34 | −0,0041 [−0,0479; +0,0399] | +0,0144 [−0,0015; +0,0301] | +0,0087 [−0,0098; +0,0276] | +0,0515 [+0,0172; +0,0840] | −0,0868 [−0,1348; −0,0392] |
| LAVE147 − LAVE45 | −0,0136 [−0,0524; +0,0230] | +0,0045 [−0,0099; +0,0189] | −0,0003 [−0,0184; +0,0183] | +0,0115 [−0,0172; +0,0398] | −0,0439 [−0,0894; +0,0038] |
| LAVE45 − PQVE34 | +0,0095 [−0,0308; +0,0498] | +0,0098 [+0,0037; +0,0157] | +0,0090 [+0,0026; +0,0147] | +0,0401 [+0,0076; +0,0731] | −0,0429 [−0,0802; −0,0057] |

**Bảng F-S2. Các cặp không có hàm nào bị đánh dấu gần trùng mã huấn luyện (1.030 hàm, 515 cặp, 503 commit).** *Nguồn:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `no_near_train`.

| Mô hình hoặc phép so | MCC | AUROC | AP | Đúng cả cặp | Xếp hạng trong cặp |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0,0849 [0,0571; 0,1134] | 0,5607 [0,5505; 0,5725] | 0,5611 [0,5501; 0,5776] | 0,0660 [0,0450; 0,0874] | 0,7262 [0,6867; 0,7645] |
| LAVE45 | 0,0933 [0,0650; 0,1229] | 0,5689 [0,5569; 0,5822] | 0,5685 [0,5555; 0,5862] | 0,1029 [0,0774; 0,1305] | 0,6913 [0,6507; 0,7323] |
| LAVE147 | 0,0644 [0,0294; 0,0986] | 0,5669 [0,5492; 0,5849] | 0,5574 [0,5391; 0,5816] | 0,1029 [0,0778; 0,1292] | 0,6369 [0,5961; 0,6777] |
| LAVE147 − PQVE34 | −0,0205 [−0,0638; +0,0222] | +0,0062 [−0,0090; +0,0212] | −0,0038 [−0,0230; +0,0158] | +0,0369 [+0,0039; +0,0699] | −0,0893 [−0,1381; −0,0405] |
| LAVE147 − LAVE45 | −0,0288 [−0,0661; +0,0073] | −0,0020 [−0,0164; +0,0112] | −0,0112 [−0,0292; +0,0073] | +0,0000 [−0,0289; +0,0289] | −0,0544 [−0,1010; −0,0078] |
| LAVE45 − PQVE34 | +0,0083 [−0,0315; +0,0500] | +0,0081 [+0,0022; +0,0143] | +0,0074 [+0,0007; +0,0137] | +0,0369 [+0,0039; +0,0720] | −0,0350 [−0,0716; +0,0000] |

## Phụ lục G. Nguồn gốc các số liệu

| Kết quả | Vị trí (repo, commit) |
|---|---|
| Bảng A–D, Phụ lục A–C, nghiên cứu đầu | GRACE-summary, commit bc4b745: `Runs-management/analysis_pa1_20261111/full_tables/`; SUP-LR fit lại trong `reproduction/donor_sup_tol1e8_20261207/` |
| Bảng E và E-S | Repo LAVE, commit 536427e: `evaluating/results/` và `LAVE_Ablations/results/` |
| Bảng F, F-S1, F-S2 | Repo LAVE, commit 05fc14f: `docs/osf/e1_test_results_20261211/metrics.csv` |
| Phân tích độ nhạy E1 | Repo LAVE, commit 0c71f82: `docs/osf/e1_sensitivity_20261213/` |
| Cầu nối 14 với 8 lượt gọi | Repo LAVE, commit 243fde2: `docs/osf/bridge_14v8_20261213/exact_frozen8/` |
| Bảng G và H | Repo LAVE, commit 7a6e541 (E2a, E2b) và 243fde2 (E2c đã sửa): `docs/osf/e2_test_results_20261213/`, `docs/osf/e2c_sup_correction_20261213/exact_frozen8/` |
| Mục 4.10, Bảng I–K | Repo LAVE, commit 5566fa1: `docs/osf/cpu_analyses_20261214/` (quy tắc trong `RULES.md`; bước 1–10 trong các thư mục con) |
| Gói tái tạo cho Mục 4.10 | Cùng thư mục, `step10_kt/`: điểm từng hàm theo ID ẩn danh, bảng nối về ID gốc, và script dựng lại các bảng trạng thái cặp, từng bước prompt, trùng dự án và đảo nhãn từ bản clone sạch với sai lệch bằng 0 |

Các tệp điểm công khai không chứa nhãn; script dựng lại lấy nhãn từ các tập chia đã công bố của PrimeVul, Devign và ReVeal.

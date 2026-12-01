# Phân tích chiều thay đổi dự đoán khi đảo nhãn ví dụ (B2 và B2-flip)

**Đích sử dụng:** Luận văn tốt nghiệp của Nguyễn Quang Dũng: chương kết quả và phần trả lời khi bảo vệ. Bài tạp chí có thể dùng lại sau, dưới dạng phân tích thăm dò.

**Trạng thái:** Phân tích thăm dò, thực hiện sau đăng ký (01/12/2026). Phân tích này không có trong kế hoạch OSF và không thay đổi kết luận khẳng định nào. Phân tích không gọi mô hình và không chỉnh ngưỡng.

**Mã và đầu ra:**
- [`Runs-management/analysis_flip_direction_20261201/flip_direction.py`](../Runs-management/analysis_flip_direction_20261201/flip_direction.py)
- [`results/summary.json`](../Runs-management/analysis_flip_direction_20261201/results/summary.json)
- [`results/rows_devign.csv`](../Runs-management/analysis_flip_direction_20261201/results/rows_devign.csv) và [`results/rows_reveal.csv`](../Runs-management/analysis_flip_direction_20261201/results/rows_reveal.csv): mỗi hàm một dòng.

## 1. Câu hỏi

Bảng C của bản thảo cho biết đảo nhãn ví dụ làm đổi 554 dự đoán trên Devign (20,28%) và 243 trên ReVeal (10,69%). Bảng đó chưa cho biết các dự đoán đổi theo chiều nào. Phân tích này trả lời ba câu:

1. Khi nhãn ví dụ bị đảo, dự đoán đi **theo** nhãn mới hiển thị hay đi **ngược** lại?
2. Các thay đổi đó sửa đúng hay làm sai, và điều này phụ thuộc vào việc nhãn thật của ví dụ có khớp với nhãn của hàm cần đoán không?
3. Hiệu ứng có mạnh hơn khi ví dụ truy hồi gần giống hàm cần đoán không?

## 2. Dữ liệu và cách tính

**Bản ghi test, seed 42:** B1, B2, B2-flip, B2-rep, B2-nolabel và B2-labelonly.
- Nguồn là các file trong `runs/final/<ds>/test/<arm>/42/import_manifest.json`. Mã băm của từng nguồn được kiểm khi đọc.
- Devign có 2.732 hàm, ReVeal có 2.274 hàm.

**Ví dụ và nhãn ví dụ:**
- Lấy từ `data/specs/<ds>_test_15arms.jsonl`. Mỗi hàm có đúng một ví dụ truy hồi.
- Hai file spec này quá lớn nên không nằm trong git; người chạy lại cần bản trên máy nhóm. Script kiểm SHA-256 của chúng với `test_specs_sha256` trong `11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json`.
- B2 hiển thị nhãn thật của ví dụ, B2-flip hiển thị nhãn ngược. Cả hai dùng cùng ví dụ và cùng câu dẫn "The following is an example, and it is {Vulnerable | Non-vulnerable}.".
- B2-nolabel dùng cùng ví dụ nhưng đổi câu dẫn thành "The following is a related example.".
- B2-labelonly thay đoạn mã ví dụ bằng câu "A function similar to the one above was labelled {…}.".

**Ngưỡng:** ngưỡng khóa của B2 trong `configs/thresholds.prereg.json`, cụ thể Devign 0,70 và ReVeal 0,12. B2-flip và B2-rep kế thừa ngưỡng này.

**Cụm:** lấy từ `runs/final/groups.csv`: 2.068 commit trên Devign, 646 file_hash trên ReVeal.

**Khoảng tin cậy:** bootstrap theo cụm, 5.000 lượt, seed 20261117.

**Độ giống:** chỉ số Jaccard trên tập token giữa mã hàm cần đoán và mã ví dụ. Đây là thước đo thô, chỉ dùng để chia nhóm.

**Đại lượng chính:**

| Ký hiệu | Định nghĩa | Đọc thế nào |
|---|---|---|
| Đổi theo / ngược nhãn | Trong các dự đoán đổi giữa B2 và B2-flip: dự đoán mới bằng nhãn B2-flip hiển thị (theo) hay bằng nhãn thật của ví dụ (ngược). | |
| Tỷ lệ theo nhãn | Tỷ lệ dự đoán trùng với nhãn đang hiển thị trong prompt. | |
| E | logit(s khi hiển thị "Vulnerable") − logit(s khi hiển thị "Non-vulnerable"). Tính trên từng hàm, cùng ví dụ và cùng câu dẫn; chỉ nhãn khác nhau. | E > 0: mô hình đi theo nhãn. E < 0: mô hình đi ngược nhãn. |
| Kéo so với nolabel | logit(s có nhãn) − logit(s B2-nolabel), lấy dấu theo nhãn hiển thị. | Dương: kéo về phía nhãn hiển thị. |
| Kéo label-only so với B1 | logit(s B2-labelonly) − logit(s B1), lấy dấu theo nhãn hiển thị. Đo tác động của câu nhãn khi không có mã ví dụ. | |

## 3. Kết quả

### 3.1. Dự đoán đổi chủ yếu theo chiều ngược nhãn hiển thị

| | Devign | ReVeal |
|---|---|---|
| Số dự đoán đổi (B2 → B2-flip) | 554 / 2.732 | 243 / 2.274 |
| Đúng → sai / sai → đúng | 294 / 260 | 100 / 143 |
| 0 → 1 / 1 → 0 | 273 / 281 | 83 / 160 |
| Đổi theo nhãn mới / ngược nhãn mới | 40 / 514 | 56 / 187 |
| **Tỷ lệ đổi ngược nhãn mới** | **92,8% [90,6; 94,8]** | **77,0% [70,5; 83,0]** |
| B2-rep: số dự đoán đổi so với B2; chênh |s| lớn nhất | 0; 0 | 0; 0 |

Trên Devign, cứ 13 dự đoán đổi thì khoảng 12 dự đoán chuyển về phía ngược với nhãn mới hiển thị. Một dự đoán chuyển ngược nhãn mới thì trùng với nhãn thật của ví dụ. Nói cách khác, mô hình có xu hướng **trả lời ngược với nhãn được hiển thị**, dù nhãn đó đúng hay sai. ReVeal có cùng chiều nhưng yếu hơn.

B2-rep không đổi dự đoán nào và trùng score tuyệt đối với B2. Vì vậy các thay đổi ở trên không đến từ dao động khi suy luận lại.

### 3.2. Hiệu ứng nhãn trên thang logit

| Đại lượng (trung bình, CI 95%) | Devign | ReVeal |
|---|---|---|
| Tỷ lệ theo nhãn, B2 (nhãn thật) | 45,0% [42,9; 47,0] | 47,0% [43,6; 50,6] |
| Tỷ lệ theo nhãn, B2-flip (nhãn đảo) | 37,6% [35,7; 39,6] | 47,2% [43,7; 50,8] |
| E, trung bình | **−2,53 [−2,65; −2,41]** | **−0,88 [−1,06; −0,71]** |
| E, trung vị | −2,36 | −0,50 |
| Tỷ lệ hàm có E < 0 | 80,9% [79,3; 82,6] | 59,0% [55,8; 62,0] |
| Kéo so với nolabel, B2 | −1,30 [−1,40; −1,20] | −0,65 [−0,81; −0,48] |
| Kéo so với nolabel, B2-flip | −1,23 [−1,33; −1,13] | −0,24 [−0,36; −0,11] |
| **Kéo label-only so với B1 (không có mã ví dụ)** | **+1,15 [+1,11; +1,20]** | **+1,51 [+1,44; +1,58]** |

**Đọc số E trên Devign:** khi mọi thứ khác giữ nguyên, hiển thị "Vulnerable" thay cho "Non-vulnerable" nhân odds dự đoán lỗ hổng với khoảng e^−2,53 ≈ 0,08 (tính trung bình trên thang log). Trên ReVeal, hệ số tương ứng là e^−0,88 ≈ 0,41.

**Hiệu ứng ngược có ở cả hai loại nhãn:**

| Trung bình theo nhãn được hiển thị trong B2 | Devign: hiện Vulnerable (n = 1.264) | Devign: hiện Non-vulnerable (n = 1.468) | ReVeal: hiện Vulnerable (n = 245) | ReVeal: hiện Non-vulnerable (n = 2.029) |
|---|---|---|---|---|
| E | −2,73 | −2,36 | −2,20 | −0,73 |
| Kéo label-only so với B1 | +0,97 | +1,32 | +1,06 | +1,56 |

Vì vậy hiện tượng này không phải là một độ lệch chung về phía một lớp.

**Điểm đáng chú ý nhất:** chỉ riêng câu nhãn, khi không có mã ví dụ (B2-labelonly), kéo dự đoán **về phía** nhãn. Khi nhãn đi kèm đoạn mã ví dụ (B2, B2-flip), dự đoán bị đẩy **ra xa** nhãn. Như vậy chiều tác động của nhãn phụ thuộc vào việc mô hình có thấy mã ví dụ hay không.

### 3.3. Đúng hay sai phụ thuộc vào nhãn thật của ví dụ

Do mô hình đi ngược nhãn, hiển thị nhãn **đúng** lại làm hại, và hiển thị nhãn **sai** lại có lợi. Bảng dưới tính độ chính xác tại ngưỡng B2.

| Nhóm | Devign: nhãn ví dụ khớp nhãn hàm (n = 1.505) | Devign: nhãn ví dụ không khớp (n = 1.227) | ReVeal: khớp (n = 1.887) | ReVeal: không khớp (n = 387) |
|---|---|---|---|---|
| Độ chính xác B2 (hiển thị nhãn thật) | 47,4% | 57,9% | 46,4% | 50,1% |
| Độ chính xác B2-flip (hiển thị nhãn đảo) | 62,0% | 37,2% | 51,0% | 38,8% |
| Đúng → sai / sai → đúng | 24 / 244 | 270 / 16 | 50 / 137 | 50 / 6 |

- **Khi nhãn ví dụ khớp với hàm cần đoán:** B2 hiển thị đúng nhãn đó và mô hình đoán ngược, nên đoán sai. Đảo nhãn thì mô hình lại đoán đúng.
- **Khi nhãn ví dụ không khớp:** điều ngược lại xảy ra.

Hai chiều này gần như triệt tiêu nhau. Đó là lý do độ chính xác tổng thay đổi ít: Devign 52,1% → 50,8%, ReVeal 47,1% → 48,9%. Trong khi đó, khoảng 1/5 dự đoán Devign đã đổi.

### 3.4. Hiệu ứng mạnh hơn khi ví dụ gần giống hàm cần đoán

| Jaccard (token) | Devign: n | Devign: nhãn ví dụ khớp | Devign: tỷ lệ đổi | Devign: E trung bình | ReVeal: n | ReVeal: nhãn ví dụ khớp | ReVeal: tỷ lệ đổi | ReVeal: E trung bình |
|---|---|---|---|---|---|---|---|---|
| [0,00; 0,50) | 995 | 57,7% | 13,3% | −1,17 | 836 | 90,8% | 8,9% | +0,10 |
| [0,50; 0,80) | 828 | 64,6% | 21,3% | −2,76 | 847 | 94,9% | 10,5% | −1,06 |
| [0,80; 0,95) | 657 | 50,5% | 25,9% | −3,71 | 371 | 77,6% | 12,1% | −1,83 |
| [0,95; 1,00] | 252 | **25,4%** | 30,2% | −4,11 | 220 | **16,4%** | 15,9% | −2,34 |

Hai quan sát:

1. **Hiệu ứng ngược tăng dần theo độ giống** trên cả hai bộ dữ liệu. Trên ReVeal, khi ví dụ ít giống (Jaccard < 0,5), hầu như không có hiệu ứng (E ≈ +0,10).
2. **Ví dụ gần như trùng khớp phần lớn mang nhãn ngược với hàm cần đoán:** chỉ 25,4% khớp trên Devign và 16,4% trên ReVeal. Điều này phù hợp với việc cả bản có lỗi và bản đã sửa của cùng một hàm cùng nằm trong dữ liệu. Phân tích này chưa kiểm cặp commit nên đây mới là giả thuyết.
   - Trong nhóm này, việc mô hình đi ngược nhãn lại tình cờ cho kết quả đúng: độ chính xác của B2 trên Devign là 66,3%, so với 49,6% khi đảo nhãn.
   - Vì vậy phần lợi mà B2 có được từ ví dụ rất giống có thể đến từ sự kết hợp giữa hành vi ngược nhãn và cặp có lỗi/đã sửa, chứ không phải từ việc mô hình học theo ví dụ.

### 3.5. Kiểm tra độ vững

**Bỏ 225 bản ghi B2-flip Devign chạy trước khi đăng ký** (I-06; các bản ghi được giữ lại trong I-10). Kết quả hầu như không đổi:

| | Devign đầy đủ | Devign bỏ 225 bản ghi |
|---|---|---|
| n | 2.732 | 2.507 |
| Số đổi (đúng → sai / sai → đúng) | 554 (294 / 260) | 506 (266 / 240) |
| Tỷ lệ đổi ngược nhãn mới | 92,8% [90,6; 94,8] | 93,3% [91,2; 95,3] |
| E trung bình | −2,53 [−2,65; −2,41] | −2,55 [−2,67; −2,43] |

ReVeal không có bản ghi B2-flip nào chạy trước khi đăng ký.

## 4. Ca minh họa

Mỗi bộ dữ liệu có ba ca đúng → sai và ba ca sai → đúng, chọn theo |E| lớn nhất (chọn tất định trong script). Cột "Nhãn ví dụ thật" là nhãn mà B2 hiển thị; B2-flip hiển thị nhãn ngược lại.

| ID | Loại | Nhãn hàm | Nhãn ví dụ thật | s B2 | s B2-flip | s B2-nolabel | Jaccard |
|---|---|---|---|---|---|---|---|
| devign:test:1981 † | đúng → sai | 0 | 1 | 0,067 | 1,000 | 0,495 | 1,00 |
| devign:test:4961 | đúng → sai | 0 | 1 | 0,006 | 1,000 | 0,998 | 0,83 |
| devign:test:14324 | đúng → sai | 1 | 0 | 1,000 | 0,090 | 0,984 | 0,94 |
| devign:test:9934 | sai → đúng | 1 | 1 | 0,007 | 1,000 | 0,944 | 0,69 |
| devign:test:4385 | sai → đúng | 1 | 1 | 0,001 | 1,000 | 0,003 | 0,80 |
| devign:test:14350 | sai → đúng | 1 | 1 | 0,008 | 1,000 | 0,999 | 0,81 |
| reveal:test:1102 | đúng → sai | 1 | 0 | 0,998 | 0,001 | 0,921 | 0,97 |
| reveal:test:889 | đúng → sai | 0 | 0 | 0,001 | 0,993 | 0,011 | 0,98 |
| reveal:test:63 | đúng → sai | 0 | 0 | 0,002 | 0,997 | 0,890 | 0,89 |
| reveal:test:263 | sai → đúng | 0 | 0 | 1,000 | 0,002 | 0,008 | 0,81 |
| reveal:test:2109 | sai → đúng | 0 | 0 | 1,000 | 0,013 | 0,135 | 0,73 |
| reveal:test:184 | sai → đúng | 0 | 0 | 1,000 | 0,028 | 0,001 | 0,71 |

† Thuộc nhóm 225 bản ghi chạy trước khi đăng ký.

Cả sáu ca Devign và bốn trong sáu ca ReVeal theo cùng một mẫu: score bật gần hết thang về phía ngược với nhãn đang hiển thị.

Hai ca reveal:test:889 và reveal:test:63 thì đi **theo** nhãn: B2 hiển thị "Non-vulnerable" cho score gần 0, B2-flip hiển thị "Vulnerable" cho score gần 1. Hai ca này thuộc nhóm 23% thay đổi đi theo nhãn mới trên ReVeal.
- Ví dụ devign:test:1981: ví dụ có cùng tập token với hàm cần đoán (Jaccard 1,00), nhưng mang nhãn ngược. Không có nhãn, score là 0,495. Hiển thị "Vulnerable" kéo score xuống 0,067. Hiển thị "Non-vulnerable" đẩy score lên 1,000.
- Các ca như reveal:test:263 và devign:test:4385 cho thấy nhãn **thật** của ví dụ khiến B2 đoán sai, dù không có nhãn thì B2-nolabel đã đoán đúng.

## 5. Diễn giải và giới hạn

**Kết luận chắc chắn được:**
- Với Qwen3-Coder-30B-A3B Q4_K_M và mẫu prompt GRACE đã tái lập, nhãn ví dụ có ảnh hưởng lớn đến dự đoán, như Bảng C đã cho thấy.
- Chiều ảnh hưởng chủ yếu **ngược** với nhãn hiển thị khi nhãn đi kèm mã ví dụ, và **xuôi** theo nhãn khi chỉ có câu nhãn.
- Vì vậy mô hình không dùng ví dụ có nhãn theo cách học từ ví dụ mà GRACE giả định.

**Chưa kết luận được về cơ chế.** Các giả thuyết dưới đây cần thí nghiệm mới, mà Giai đoạn 1 không làm:
- (a) Mô hình hiểu ví dụ như một **đối chứng**: hàm cần đoán khác ví dụ nên mang nhãn kia.
- (b) **Thứ tự các khối prompt** ảnh hưởng: ví dụ đứng sau câu hỏi và ngay trước "Answer (0 or 1):".
- (c) **Cặp có lỗi/đã sửa** trong dữ liệu khiến hành vi ngược nhãn được củng cố ở các ca rất giống.

**Giới hạn:**
- Đây là phân tích hậu kiểm, làm sau khi đã thấy kết quả test. CI chỉ mô tả độ bất định và không mang ý nghĩa kiểm định khẳng định. Không hiệu chỉnh đa so sánh.
- So sánh với B2-nolabel bị lẫn khác biệt về câu dẫn ("a related example" so với "an example, and it is …"). Đại lượng sạch nhất là E: B2 và B2-flip chỉ khác nhau đúng một từ nhãn.
- Độ chính xác phụ thuộc ngưỡng (B2 0,70 và 0,12). Các đại lượng trên thang logit (E, kéo) không phụ thuộc ngưỡng.
- Jaccard trên tập token là thước đo thô. Nhận định về cặp có lỗi/đã sửa chưa được kiểm bằng commit.
- Chỉ có một mô hình và một seed. Chưa biết hiện tượng này có xuất hiện ở mô hình khác không.

## 6. Gợi ý dùng trong luận văn

**Chương kết quả:**
- Đặt ngay sau Bảng C, thành một tiểu mục "Chiều tác động của nhãn ví dụ".
- Dùng bảng 3.1 và bảng 3.2, dòng E và dòng label-only.
- Hình gợi ý: E trung bình theo nhóm Jaccard cho hai bộ dữ liệu, vẽ từ `rows_*.csv`.

**Chương thảo luận:** câu tóm tắt gợi ý:
> "Đảo nhãn ví dụ làm đổi khoảng 1/5 dự đoán trên Devign, nhưng 93% thay đổi đi ngược nhãn mới. Khi có mã ví dụ, mô hình có xu hướng trả lời ngược nhãn hiển thị; khi chỉ có câu nhãn, mô hình đi theo nhãn. Vì vậy phần đóng góp của ví dụ truy hồi trong B2 không thể hiểu là học từ ví dụ."

**Câu hỏi bảo vệ có thể gặp:**
- *"Nhạy với nhãn có nghĩa là mô hình dùng nhãn ví dụ không?"* Có dùng, nhưng theo chiều ngược. Xem E và bảng 3.3.
- *"Có phải do 225 bản ghi đã xem trước?"* Không. Bỏ đi kết quả không đổi (mục 3.5).
- *"Có phải do suy luận không tất định?"* Không. B2-rep trùng tuyệt đối với B2.

**Phân loại:** khi đưa vào luận văn, ghi rõ đây là phân tích thăm dò, làm sau đăng ký. Mục này đã được ghi trong `CHANGES_AFTER_PREREG.md`, ngày 01/12/2026.

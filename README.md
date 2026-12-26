# Đồ án An toàn thông tin | Khai phá vai trò trong hệ thống phân quyền RBAC

**Đề tài** — Thực nghiệm mô hình Bag of Words và PUCC-IDF theo bài báo *A bag of words model for efficient discovery of roles in access control systems*.

## Nguồn mã và phần em thực hiện

**Em tải mã nguồn có sẵn từ kho [carblu/rm-idf trên GitHub](https://github.com/carblu/rm-idf) để nghiên cứu và thực nghiệm thêm.** Các thuật toán CRM, PUCC-R, PUCC-C và PUCC-IDF cùng phần cài đặt gốc là công trình của các tác giả đi trước. Em không tự đề xuất các thuật toán này hay viết lại toàn bộ chương trình từ đầu.

Trong đồ án này, em tập trung vào ba công việc sau.

1. **Chuẩn bị và kiểm tra dữ liệu.** Em sử dụng hai bộ dữ liệu có sẵn là Domino và synt_5k_4k, thống kê số người dùng, số quyền và số cặp phân quyền để kiểm tra đầu vào.
2. **Điều chỉnh mã để chạy thực nghiệm.** Em chỉnh sửa một số đoạn trong `code/pucc-idf/pucc_idf.py`, trong đó có bước sắp xếp danh sách quyền trước khi chọn hoặc lấy mẫu ngẫu nhiên. Có thể xem các thay đổi so với mã gốc trong [source_changes.txt](source_changes.txt).
3. **Thực nghiệm bổ sung và phân tích kết quả.** Em bổ sung các chương trình trong [my_experiments/](my_experiments/) để thử nhiều giới hạn số quyền trên mỗi vai trò, so sánh các phương pháp, kiểm tra quyền sau khi dựng lại mô hình và vẽ biểu đồ. Em cũng đối chiếu WSC thu được với Bảng 17 của bài báo và ghi nhận các trường hợp sai lệch.

Phần đóng góp của em là **tổ chức thực nghiệm, kiểm tra khả năng tái lập và phân tích kết quả trên nền mã nguồn có sẵn**. Giảng viên có thể xem [README gốc](README_original.md) để đối chiếu với phần thực nghiệm trình bày dưới đây.

## Câu hỏi nghiên cứu

Đồ án trả lời câu hỏi **có thể gom các quyền đang cấp riêng cho từng người thành các vai trò dễ quản lý hơn mà vẫn giữ đúng quyền của từng người hay không?** Chương trình Python đọc dữ liệu phân quyền, tạo vai trò, kiểm tra kết quả và so sánh chi phí quản lý giữa các phương pháp.

## 1. Hướng dẫn xem nhanh cho giảng viên

Các liên kết dưới đây hoạt động khi mở README trong thư mục `rm-idf` đã giải nén. Trong VS Code, nhấn **Ctrl + Shift + V** để xem bản trình bày Markdown.

| Mục đích | Tệp nên mở | Nội dung cần kiểm tra |
|---|---|---|
| Xem kết luận trước khi cài Python | [06_final_report.txt](my_experiments/paper_comparison_final/06_final_report.txt) | Số lần chạy, tỷ lệ trùng khớp và sai số so với Bảng 17 |
| Kiểm tra từng cấu hình | [02_full_paper_comparison.csv](my_experiments/paper_comparison_final/02_full_paper_comparison.csv) | So sánh hai cột `paper_wsc` và `actual_wsc` |
| Xem kết quả bằng hình | [Biểu đồ WSC](my_experiments/paper_comparison_final/Hinh_01_Doi_chieu_WSC.png) · [Bản đồ sai lệch](my_experiments/paper_comparison_final/Hinh_02_Heatmap_sai_lech.png) | Xác định cấu hình có chênh lệch |
| So sánh CRM, PUCC-R và PUCC-C | [comparison_two_datasets.csv](my_experiments/comparison_two_datasets.csv) | Lọc theo cùng bộ dữ liệu và cùng MPR |
| Chạy trực tiếp | Mục 4 và 5 | Kiểm tra đầu vào, chạy PUCC-IDF trên Domino rồi đối chiếu WSC |

**Kết quả chính trong bộ tệp nộp.** Trên `synt_5k_4k.txt`, 42/48 cấu hình có WSC trùng với giá trị tham chiếu trong mã đối chiếu Bảng 17. Cả 48 cấu hình đều qua kiểm tra hợp lệ của chương trình. Tỷ lệ 87,50% đo mức trùng khớp WSC với bài báo, không biểu thị tỷ lệ quyền được cấp đúng.

## 2. Bài toán và cách tiếp cận

Ví dụ, An có quyền đọc và sửa, Bình chỉ có quyền đọc. Có thể tạo vai trò **Người đọc** cho cả hai và vai trò **Người sửa** riêng cho An. Khi kiểm tra, ta lấy hợp các quyền từ mọi vai trò của từng người. Nếu Bình có thêm quyền sửa hoặc An mất quyền đọc thì kết quả cần được xem lại.

Trong cách biểu diễn Bag of Words, mỗi người dùng tương ứng với một tài liệu, mỗi quyền tương ứng với một từ. Quyền xuất hiện ở ít người có trọng số IDF cao hơn. PUCC-IDF dùng thông tin này để chọn người dùng hoặc chọn quyền khi tạo vai trò. Chẳng hạn, nhánh `selection=idf` ưu tiên quyền có IDF thấp, tức là quyền phổ biến hơn.

| Ký hiệu | Cách hiểu và cách đọc kết quả |
|---|---|
| UPA | Tập các cặp người dùng – quyền ban đầu |
| Roles | Số vai trò được tạo |
| UA | Số liên kết người dùng – vai trò |
| PA | Số liên kết vai trò – quyền |
| MPR | Số quyền tối đa trong một vai trò. Một người có thể nhận nhiều vai trò |
| WSC | Chi phí cấu trúc trong đồ án, tính bằng **Roles + UA + PA**. Với cùng dữ liệu và ràng buộc, WSC thấp hơn nghĩa là mô hình hợp lệ cần ít thành phần hơn |
| missing / excess | Số cặp bị thiếu / được cấp thêm khi dựng lại UPA. Cả hai bằng 0 nghĩa là khôi phục chính xác |
| runtime | Thời gian chạy tính bằng giây. Cột `runtime_ms` dùng mili giây |

## 3. Dữ liệu và cấu trúc thư mục

Mỗi dòng trong tệp TXT gồm hai mã cách nhau bằng khoảng trắng. Ví dụ, dòng `3 1` trong Domino cho biết người dùng 3 có quyền 1. Chương trình đếm các cặp phân biệt.

| Tệp trong `datasets/` | Người dùng | Quyền | Cặp phân biệt | Mục đích |
|---|---:|---:|---:|---|
| `domino.txt` | 79 | 231 | 730 | Chạy minh họa và kiểm tra chi tiết |
| `synt_5k_4k.txt` | 4.875 | 4.029 | 13.787 | Thực nghiệm quy mô lớn và đối chiếu Bảng 17 |

### Mã nguồn và tài liệu

| Đường dẫn | Vai trò |
|---|---|
| `code/pucc-idf/rm.py` | Lớp Mining dùng chung, xử lý dữ liệu và tính chỉ số |
| `code/pucc-idf/pucc_idf.py` | Cài đặt PUCC-IDF, PUCC-R và PUCC-C |
| `code/pucc-idf/crm.py` | Cài đặt CRM để so sánh |
| `code/pucc-idf/experiments.py`, `test_domino.py` | Các chương trình thử nghiệm trong thư mục thuật toán |
| `code/prucc-idf/`, `code/erupdc-idf/` | Các họ thuật toán khác trong kho gốc, nằm ngoài quy trình tái lập ở mục 6 |
| `my_experiments/` | Các chương trình điều phối thực nghiệm, CSV, nhật ký và hình minh họa |
| `manifest.csv`, `source_changes.txt` | Thông tin nguồn, mã kiểm tra dữ liệu và bản ghi thay đổi mã nguồn |
| `README_original.md`, `Additional Material.pdf`, `LICENSE` | Giới thiệu gốc, tài liệu bổ sung và giấy phép của kho mã |
| `requirements.txt` | Danh sách gói của môi trường ban đầu, gồm nhiều gói ngoài phạm vi thực nghiệm |

### Các chương trình trong `my_experiments/`

| Tên tệp | Công việc |
|---|---|
| `inspect_upa.py`, `inspect_main_dataset.py` | Thống kê dữ liệu đầu vào và khảo sát bộ dữ liệu chính |
| `run_one_role_per_user.py`, `baseline_one_role_per_user.py` | Tạo mốc so sánh bằng cách gán một vai trò riêng cho mỗi người |
| `run_crm.py`, `run_crm_main.py` | Chạy CRM trên Domino và bộ tổng hợp |
| `run_pucc_rc_main.py` | Chạy các biến thể PUCC-R và PUCC-C trên bộ chính |
| `run_pucc_idf.py`, `run_pucc_idf_experiments.py` | Chạy một cấu hình mẫu hoặc khảo sát nhiều cấu hình trên Domino |
| `run_rm_idf_main.py`, `run_paper_comparison.py` | Tạo hai nhóm kết quả PUCC-IDF dùng cho đối chiếu |
| `compare_full_paper.py` | Ghép kết quả, tính sai số và xuất báo cáo trong `paper_comparison_final/` |
| `compare_two_datasets.py`, `visualize_two_datasets.py` | Tổng hợp CRM và PUCC-R/C, sau đó vẽ biểu đồ |
| `baseline_clustering.py`, `run_jaccard_epc.py`, `run_jaccard_epc_main.py` | Thực nghiệm bổ sung về gom nhóm theo độ tương đồng Jaccard |
| `visualize_idf_jaccard.py` | Tổng hợp và vẽ kết quả IDF, Jaccard trong `comparison_figures/` |

## 4. Cài đặt trên Windows bằng PowerShell

1. Giải nén ZIP. Mở thư mục **rm-idf** chứa trực tiếp `code`, `datasets` và `my_experiments`.
2. Mở PowerShell tại thư mục này. Có thể gõ `powershell` trên thanh địa chỉ File Explorer rồi nhấn Enter.
3. Dùng Python 3.11. Nếu máy chưa có, cài Python 3.11 kèm Python Launcher, mở lại PowerShell rồi thực hiện các lệnh sau.

~~~powershell
py -3.11 --version
Get-ChildItem
py -3.11 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install numpy==2.2.4 pandas==2.2.3 matplotlib==3.10.1 scikit-learn==1.6.1
& $py -c "import numpy, pandas, matplotlib, sklearn; print('OK')"
~~~

Khi thấy `OK`, môi trường đã sẵn sàng. Lệnh trên chọn các thư viện phục vụ phân tích, vẽ biểu đồ và gom nhóm từ danh sách gốc. Riêng ba lệnh demo ở mục 5 chỉ cần Python và mã nguồn đi kèm. Có thể bỏ qua bước cài thư viện nếu chỉ chạy demo đó.

**Khi mở PowerShell mới**, vào lại thư mục dự án và chạy lại dòng gán `$py`. Cách gọi trực tiếp này không cần kích hoạt môi trường hay thay đổi chính sách PowerShell.

Trên Linux hoặc macOS, dùng `python3.11 -m venv .venv`, sau đó thay `& $py` trong các lệnh bằng `.venv/bin/python` và dùng dấu `/` cho đường dẫn.

## 5. Chạy demo và tự kiểm tra

Chạy từng lệnh từ thư mục gốc. Các chương trình xuất CSV có thể ghi đè kết quả cũ. Nên giữ ZIP ban đầu để đối chiếu.

~~~powershell
& $py my_experiments/inspect_upa.py
& $py my_experiments/run_pucc_idf.py
& $py my_experiments/run_crm.py
~~~

1. **Kiểm tra dữ liệu.** Đối chiếu với bảng ở mục 3. Cả hai bộ đều phải có `Invalid lines: 0`.
2. **Kiểm tra PUCC-IDF.** Với Domino, MPR = 41, `upa / len / first`, kết quả chạy thử là 27 vai trò, 171 liên kết UA và 399 liên kết PA. Tính lại **27 + 171 + 399 = 597**. Chương trình in `Valid solution: True` và `Missing permissions (verify): 0`.
3. **Kiểm tra CRM.** Chương trình chạy MPR bằng 3, 8, 16 và 209. Cuối màn hình cần có `All configurations exact: True` và `All WSC correct: True`. Mở [kết quả CRM](my_experiments/crm_domino_mpr_results.csv) để kiểm tra từng hàng.

**Vì sao CRM in Verify = 93?** Ở MPR = 3, phép đếm nội bộ ghi nhận 637 cặp sau khi gom nhóm. Chênh lệch với 730 cặp ban đầu là 93. Khi dựng lại quyền cho đủ 79 người, chương trình thu được 730 cặp, thiếu 0 và thừa 0. Vì vậy, hãy đọc thêm `exact`, `missing` và `excess` trước khi kết luận.

## 6. Tái lập kết quả đối chiếu Bảng 17

### Cách A — Tạo lại báo cáo từ CSV đi kèm

~~~powershell
& $py my_experiments/compare_full_paper.py
Get-Content my_experiments/paper_comparison_final/06_final_report.txt
~~~

Lệnh này đọc hai CSV đã có và tính lại bảng, hình, báo cáo. Phù hợp để kiểm tra nhanh phép tổng hợp.

### Cách B — Chạy lại từ dữ liệu đầu vào

~~~powershell
& $py my_experiments/run_rm_idf_main.py
& $py my_experiments/run_paper_comparison.py
& $py my_experiments/compare_full_paper.py
~~~

Chờ từng lệnh hoàn tất trước khi chạy lệnh tiếp theo. Lệnh đầu tạo `rm_idf_main_results.csv` cho MPR 3, 8, 16. Lệnh thứ hai tạo `paper_comparison_results.csv` cho MPR 4, 12. Báo cáo cuối chỉ lấy **4, 8, 12, 16** theo Bảng 17.

Mỗi mức MPR có 12 biến thể. Đọc mã từ trái sang phải theo bảng sau.

| Vị trí | Tham số | Giá trị |
|---|---|---|
| 1 | Ma trận quyền | O = `upa`, U = `uncupa` |
| 2 | Tiêu chí chọn người dùng | L = số quyền ít nhất, I = tổng IDF thấp nhất |
| 3 | Cách chọn quyền | F = lấy theo thứ tự, R = ngẫu nhiên, I = ưu tiên IDF thấp |

Mỗi mức có 8 biến thể chạy một lần và 4 biến thể ngẫu nhiên chạy ba lần với seed 0, 1, 2. Do đó có **4 × 12 = 48 cấu hình** và **4 × (8 + 4 × 3) = 80 lượt chạy**. Với biến thể ngẫu nhiên, bảng dùng WSC trung bình.

### Đọc kết quả trong `my_experiments/paper_comparison_final/`

| Tệp | Nội dung |
|---|---|
| `01_combined_raw_results.csv` | 80 lượt riêng lẻ để truy ngược từng lần chạy |
| `02_full_paper_comparison.csv` | 48 cấu hình, số lượt, WSC trung bình, độ lệch chuẩn, tính hợp lệ và sai số |
| `03_actual_wsc_table.csv`, `04_paper_wsc_table.csv` | Hai bảng WSC thực nghiệm và tham chiếu |
| `05_error_percentage_table.csv` | Sai lệch phần trăm theo biến thể và MPR |
| `06_final_report.txt` | Tổng kết và cấu hình có WSC thấp nhất tại từng MPR |
| `Hinh_01` đến `Hinh_05` | Đối chiếu WSC, sai lệch, tỷ lệ tái lập, thời gian và WSC tốt nhất |

**Ví dụ đối chiếu.** Tại MPR = 4, OLF đạt 16.598, trùng giá trị tham chiếu. OLR có WSC trung bình 16.621,33 so với 16.608, lệch khoảng 0,080283%. Đây là sai lệch tuyệt đối theo phần trăm lớn nhất trong bảng. Cả sáu trường hợp chênh lệch đều thuộc nhóm chọn ngẫu nhiên.

Ở MPR = 12 và 16, OIF đạt WSC **16.304**. Mốc một vai trò cho mỗi người là 4.875 + 4.875 + 13.787 = 23.537. Mức giảm tương ứng khoảng **30,73%**. Mốc này dùng để đo chi phí ban đầu và có thể vượt giới hạn MPR của từng cấu hình.

## 7. Xem thêm kết quả trên hai bộ dữ liệu

~~~powershell
& $py my_experiments/compare_two_datasets.py
& $py my_experiments/visualize_two_datasets.py
~~~

Bước tổng hợp sử dụng bốn CSV có sẵn trong `my_experiments/` gồm `crm_domino_mpr_results.csv`, `pucc_rc_domino_mpr_results.csv`, `crm_main_results.csv` và `pucc_rc_main_results.csv`. Kết quả nằm trong `comparison_two_datasets.csv` và [thư mục biểu đồ](my_experiments/comparison_figures/).

Ví dụ trên Domino tại MPR = 8, PUCC-R đạt WSC 574, CRM đạt 846 và PUCC-C đạt 1.782. PUCC-R có chi phí thấp nhất trong ba phương pháp ở cấu hình này. Khi xem các thử nghiệm Jaccard, cần kiểm tra cả quyền thừa vì độ bao phủ 100% vẫn có thể đi kèm cấp dư quyền.

## 8. Giới thiệu các bảng và biểu đồ thực nghiệm

Để đánh giá một kết quả, em kiểm tra quyền bị thiếu và quyền được cấp thêm trước, sau đó mới so sánh WSC và thời gian chạy. Hai nhóm hình dưới đây được đánh số riêng trong từng thư mục. Nhấn vào tên bảng hoặc số hình để mở tệp tương ứng.

### 8.1. Bảng số liệu dùng để so sánh các phương pháp

| Bảng | Mỗi dòng thể hiện điều gì? | Cách sử dụng |
|---|---|---|
| [So sánh hai bộ dữ liệu](my_experiments/comparison_two_datasets.csv) | Một thuật toán tại một mức MPR trên một bộ dữ liệu | Lọc cùng `dataset` và `mpr`, rồi so sánh `roles`, `ua`, `pa` và `wsc` |
| [Tổng hợp PUCC-IDF](my_experiments/comparison_figures/idf_summary.csv) | Một tổ hợp ma trận, tiêu chí chọn người dùng và cách chọn quyền | Giữ cố định các cột còn lại để xem tác động của một tham số |
| [Cấu hình PUCC-IDF tốt nhất](my_experiments/comparison_figures/best_idf_configs.csv) | Cấu hình có WSC thấp nhất trong các cấu hình đã thử cho từng bộ dữ liệu và MPR | Tra lại thông số để chạy thử. Ô thời gian trống nghĩa là bảng thiếu số liệu đó |
| [Tổng hợp Jaccard Union](my_experiments/comparison_figures/jaccard_union_summary.csv) | Một ngưỡng khoảng cách trên bộ tổng hợp | Đọc đồng thời số vai trò, WSC và số cặp người dùng – quyền được cấp dư |

### 8.2. Mười biểu đồ so sánh trong `comparison_figures/`

| Biểu đồ | Câu hỏi cần trả lời khi đọc hình |
|---|---|
| [01 · Số vai trò](my_experiments/comparison_figures/01_roles.png) | Khi thay đổi MPR, mỗi phương pháp cần bao nhiêu vai trò? |
| [02 · Chi phí WSC](my_experiments/comparison_figures/02_wsc.png) | Tại cùng MPR, phương pháp nào có tổng chi phí thấp nhất? |
| [03 · Liên kết UA](my_experiments/comparison_figures/03_ua.png) | Cần bao nhiêu lượt gán vai trò cho người dùng? |
| [04 · Liên kết PA](my_experiments/comparison_figures/04_pa.png) | Cần bao nhiêu lượt gán quyền cho các vai trò? |
| [05 · Thời gian chạy](my_experiments/comparison_figures/05_runtime.png) | Thuật toán nào chạy nhanh hơn? Trục thời gian dùng giây và thang logarit, nên so sánh theo tỷ lệ |
| [06 · Mức giảm WSC](my_experiments/comparison_figures/06_wsc_reduction.png) | Tiết kiệm bao nhiêu phần trăm so với mốc một vai trò cho mỗi người? Giá trị âm nghĩa là chi phí tăng |
| [07 · Cách chọn quyền](my_experiments/comparison_figures/07_idf_selection.png) | Khi cố định `upa` và `len`, WSC thay đổi thế nào giữa chọn theo thứ tự, ngẫu nhiên và IDF? |
| [08 · So sánh cấu hình IDF tốt nhất](my_experiments/comparison_figures/08_best_idf_comparison.png) | Cấu hình IDF có WSC thấp nhất ở từng MPR đạt kết quả ra sao so với các phương pháp khác? |
| [09 · Số vai trò khi gom nhóm](my_experiments/comparison_figures/09_jaccard_union_roles.png) | Khi tăng ngưỡng khoảng cách Jaccard, số vai trò còn lại là bao nhiêu? |
| [10 · WSC và quyền dư](my_experiments/comparison_figures/10_jaccard_union_tradeoff.png) | Chi phí giảm đi kèm bao nhiêu cặp quyền được cấp thêm? Hai đường biểu diễn hai đại lượng khác nhau |

**Ví dụ đọc Hình 01–04.** Trên Domino, PUCC-R giảm từ 98 xuống 51 vai trò khi MPR tăng từ 3 lên 8. UA giảm từ 347 xuống 227 nhưng PA tăng từ 262 lên 296. Cộng ba thành phần cho thấy WSC vẫn giảm từ 707 xuống 574. Đây là lý do cần xem cả UA và PA khi giải thích biến động WSC.

**Ví dụ đọc Hình 09–10.** Bảng Jaccard Union đi kèm chỉ có số liệu cho `synt_5k_4k.txt`. Khi ngưỡng tăng từ 0,2 lên 0,8, WSC giảm từ 20.122 xuống 13.889 nhưng số cặp quyền dư tăng từ 145 lên 12.121. Nếu yêu cầu giữ nguyên quyền ban đầu, cả hai cấu hình đều chưa đáp ứng.

### 8.3. Năm biểu đồ đối chiếu Bảng 17 trong `paper_comparison_final/`

Các hình này dùng bộ `synt_5k_4k.txt`. Mỗi cột trong các bảng 03–05 tương ứng một mức MPR, mỗi hàng là một biến thể. Đọc cùng một ô ở ba bảng để lần lượt xem WSC thực nghiệm, WSC tham chiếu và sai lệch.

| Biểu đồ | Bảng nguồn và cách đọc |
|---|---|
| [Hình 01 · Đối chiếu WSC](my_experiments/paper_comparison_final/Hinh_01_Doi_chieu_WSC.png) | So sánh [bảng 03](my_experiments/paper_comparison_final/03_actual_wsc_table.csv) với [bảng 04](my_experiments/paper_comparison_final/04_paper_wsc_table.csv) theo cùng biến thể và MPR |
| [Hình 02 · Bản đồ sai lệch](my_experiments/paper_comparison_final/Hinh_02_Heatmap_sai_lech.png) | Tra [bảng 05](my_experiments/paper_comparison_final/05_error_percentage_table.csv). Giá trị 0 là trùng khớp, dương là cao hơn và âm là thấp hơn tham chiếu |
| [Hình 03 · Tỷ lệ tái lập](my_experiments/paper_comparison_final/Hinh_03_Ty_le_tai_lap.png) | Đếm `exact_match=True` trong [bảng 02](my_experiments/paper_comparison_final/02_full_paper_comparison.csv). MPR 4, 8, 12 và 16 lần lượt có 8, 10, 12 và 12 cấu hình trùng trên tổng số 12 cấu hình mỗi mức |
| [Hình 04 · Thời gian chạy](my_experiments/paper_comparison_final/Hinh_04_Runtime.png) | So sánh `runtime_mean` tính bằng giây. Mở [bảng 01](my_experiments/paper_comparison_final/01_combined_raw_results.csv) để xem từng lượt chạy |
| [Hình 05 · WSC tốt nhất](my_experiments/paper_comparison_final/Hinh_05_Best_WSC.png) | Tìm giá trị nhỏ nhất của từng cột trong bảng 03. Đối chiếu tên biến thể với [báo cáo 06](my_experiments/paper_comparison_final/06_final_report.txt) |

**Hai phép kiểm tra khác nhau.** Cột `exact` trong kết quả CRM cho biết quyền dựng lại có trùng với quyền ban đầu hay không. Cột `exact_match` trong bảng đối chiếu cho biết WSC có trùng số liệu bài báo hay không. Một phương án có thể giữ đúng quyền dù WSC khác giá trị tham chiếu.

## 9. Xử lý lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| PowerShell không nhận `py` | Kiểm tra `python --version`. Nếu đúng Python 3.11, dùng `python -m venv .venv` |
| Không tìm thấy tệp hoặc thư mục | Chạy `Get-ChildItem` và kiểm tra có đủ ba thư mục ở mục 4. Giải nén toàn bộ ZIP trước khi chạy |
| `ModuleNotFoundError` | Chạy lại lệnh cài thư viện bằng đúng `& $py -m pip` ở mục 4 |
| `PermissionError` khi xuất CSV | Đóng tệp đang mở trong Excel rồi chạy lại |
| Excel hiển thị CSV trong một cột | Dùng Data → From Text/CSV, chọn UTF-8 và dấu phẩy |
| Báo cáo thiếu lượt chạy | Kiểm tra hai CSV đầu vào, chạy lại lần lượt các lệnh ở mục 6B nếu lần trước bị ngắt |

## 10. Nguồn và phạm vi đối chiếu

Đồ án sử dụng [kho mã rm-idf](https://github.com/carblu/rm-idf) làm cơ sở. Có thể xem [bản ghi thay đổi](source_changes.txt) và [thông tin dữ liệu](manifest.csv) để phân biệt mã nguồn nền với phần thực nghiệm. Các giá trị tham chiếu của Bảng 17 được khai báo trong `compare_full_paper.py`. Khi kiểm tra độc lập, đối chiếu các giá trị này với tài liệu nghiên cứu. Thời gian thực thi phụ thuộc máy và môi trường Python.

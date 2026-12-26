# Sơ đồ và biểu đồ thực nghiệm RBAC

Báo cáo sử dụng mã nguồn có sẵn từ [carblu/rm-idf](https://github.com/carblu/rm-idf). Phần thực nghiệm bổ sung khảo sát các cấu hình và so sánh kết quả trên Domino và synt_5k_4k.

[Thuật toán](#01-rbac) · [Dữ liệu](#02-data) · [Kết quả](#03-results) · [Đối chiếu](#04-extra)

<a id="01-rbac"></a>

## Mô hình RBAC và quy trình thuật toán

### 01. Minh họa quan hệ người dùng – vai trò – quyền

![Minh họa quan hệ người dùng – vai trò – quyền](01-rbac/01.png)

### 02. Minh họa ma trận UPA

![Minh họa ma trận UPA](01-rbac/02.png)

### 03. One Role per User

![One Role per User](01-rbac/03.png)

### 04. Quy trình Jaccard-Union

![Quy trình Jaccard-Union](01-rbac/04.png)

### 05. Minh họa quyền cấp thừa

![Minh họa quyền cấp thừa](01-rbac/05.png)

### 06. Quy trình Jaccard-EPC

![Quy trình Jaccard-EPC](01-rbac/06.png)

### 07. Minh họa quyền chung và quyền riêng

![Minh họa quyền chung và quyền riêng](01-rbac/07.png)

### 08. Quy trình PUCC-R

![Quy trình PUCC-R](01-rbac/08.png)

### 09. Quy trình PUCC-C

![Quy trình PUCC-C](01-rbac/09.png)

### 10. Quy trình CRM

![Quy trình CRM](01-rbac/10.png)

### 11. Phân biệt quyền đúng, quyền thiếu và quyền cấp thừa

![Phân biệt quyền đúng, quyền thiếu và quyền cấp thừa](01-rbac/11.png)

<a id="02-data"></a>

## Đặc điểm dữ liệu

### 12. Phân bố số quyền theo người dùng

![Phân bố số quyền theo người dùng](02-data/12.png)

### 13. Quy mô dữ liệu

![Quy mô dữ liệu](02-data/13.png)

### 14. Phân bố tần suất

![Phân bố tần suất](02-data/14.png)

### 15. Bản đồ nhiệt UPA

![Bản đồ nhiệt UPA](02-data/15.png)

### 16. Quy mô và mật độ – a

![Quy mô và mật độ – a](02-data/16.png)

### 17. Quy mô và mật độ – b

![Quy mô và mật độ – b](02-data/17.png)

### 18. Phân bố quyền và người dùng – a

![Phân bố quyền và người dùng – a](02-data/18.png)

### 19. Phân bố quyền và người dùng – b

![Phân bố quyền và người dùng – b](02-data/19.png)

### 20. Ma trận UPA – a

![Ma trận UPA – a](02-data/20.png)

### 21. Ma trận UPA – b

![Ma trận UPA – b](02-data/21.png)

### 22. Phân bố IDF – a

![Phân bố IDF – a](02-data/22.png)

### 23. Phân bố IDF – b

![Phân bố IDF – b](02-data/23.png)

### 24. Top 20 theo số quan hệ UPA – a

![Top 20 theo số quan hệ UPA – a](02-data/24.png)

### 25. Top 20 theo số quan hệ UPA – b

![Top 20 theo số quan hệ UPA – b](02-data/25.png)

<a id="03-results"></a>

## Kết quả thực nghiệm

### 26. So sánh số lượng vai trò

![So sánh số lượng vai trò](03-results/26.png)

### 27. Ảnh hưởng của MPR đến WSC

![Ảnh hưởng của MPR đến WSC](03-results/27.png)

### 28. So sánh UA và PA tại MPR = 16

![So sánh UA và PA tại MPR = 16](03-results/28.png)

### 29. Thời gian thực thi PUCC-R và PUCC-C

![Thời gian thực thi PUCC-R và PUCC-C](03-results/29.png)

### 30. Thời gian thực thi CRM

![Thời gian thực thi CRM](03-results/30.png)

### 31. Ảnh hưởng của ngưỡng phân cụm đến số vai trò

![Ảnh hưởng của ngưỡng phân cụm đến số vai trò](03-results/31.png)

### 32. Đánh đổi giữa WSC và quyền cấp thừa

![Đánh đổi giữa WSC và quyền cấp thừa](03-results/32.png)

### 33. So sánh WSC trên Domino

![So sánh WSC trên Domino](03-results/33.png)

### 34. Ảnh hưởng chiến lược lựa chọn đến WSC

![Ảnh hưởng chiến lược lựa chọn đến WSC](03-results/34.png)

### 35. So sánh WSC với cấu hình tốt nhất trong khảo sát

![So sánh WSC với cấu hình tốt nhất trong khảo sát](03-results/35.png)

### 36. Hiệu quả thay đổi cấu hình trên Domino

![Hiệu quả thay đổi cấu hình trên Domino](03-results/36.png)

<a id="04-extra"></a>

## Biểu đồ bổ sung và đối chiếu

### 37. So sánh Roles và WSC trên hai bộ dữ liệu

![So sánh Roles và WSC trên hai bộ dữ liệu](04-extra/37.png)

### 38. So sánh Roles và WSC trên hai bộ dữ liệu

![So sánh Roles và WSC trên hai bộ dữ liệu](04-extra/38.png)

### 39. So sánh quan hệ UA và PA

![So sánh quan hệ UA và PA](04-extra/39.png)

### 40. So sánh quan hệ UA và PA

![So sánh quan hệ UA và PA](04-extra/40.png)

### 41. So sánh Runtime và tỷ lệ giảm WSC

![So sánh Runtime và tỷ lệ giảm WSC](04-extra/41.png)

### 42. So sánh Runtime và tỷ lệ giảm WSC

![So sánh Runtime và tỷ lệ giảm WSC](04-extra/42.png)

### 43. Khảo sát IDF và cấu hình tốt nhất

![Khảo sát IDF và cấu hình tốt nhất](04-extra/43.png)

### 44. Đối chiếu WSC

![Đối chiếu WSC](04-extra/44.png)

### 45. Sai lệch WSC

![Sai lệch WSC](04-extra/45.png)

### 46. Số vai trò và quyền cấp thừa của Union

![Số vai trò và quyền cấp thừa của Union](04-extra/46.png)

### 47. Kết quả EPC trên Domino

![Kết quả EPC trên Domino](04-extra/47.png)

### 48. Kết quả EPC trên synt_5k_4k

![Kết quả EPC trên synt_5k_4k](04-extra/48.png)


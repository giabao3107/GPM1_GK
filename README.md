# Dự Báo Giá Cổ Phiếu Ngành Ngân Hàng Việt Nam Dựa Trên Phân Tích Cảm Xúc Tin Tức

Dự án khoa học dữ liệu toàn diện phân tích mối quan hệ giữa cảm xúc tin tức và giá cổ phiếu ngành ngân hàng Việt Nam, xây dựng các mô hình dự đoán để dự báo giá cổ phiếu dựa trên các đặc trưng cảm xúc.

## Tổng Quan Dự Án

Dự án này kết hợp thu thập dữ liệu web, xử lý ngôn ngữ tự nhiên và học máy để dự đoán giá cổ phiếu ngành ngân hàng Việt Nam bằng cách phân tích cảm xúc tin tức. Hệ thống thu thập các bài báo từ CafeF.vn, phân tích cảm xúc và tương quan với giá cổ phiếu lịch sử của 27 ngân hàng Việt Nam để xây dựng các mô hình dự đoán.

## Tính Năng

- Thu thập dữ liệu tin tức tài chính từ CafeF.vn
- Thu thập dữ liệu giá cổ phiếu lịch sử cho 27 ngân hàng Việt Nam sử dụng API vnstock
- Lọc và tiền xử lý dữ liệu theo khoảng thời gian cụ thể
- Tiền xử lý văn bản và phân tích cảm xúc (TextBlob, VADER)
- Trích xuất đặc trưng cho phân tích chuỗi thời gian
- Nhiều mô hình học máy (Random Forest, XGBoost, LightGBM, ARIMA, v.v.)
- Tạo Chỉ Số Ngành Ngân Hàng sử dụng giá trung vị của tất cả các ngân hàng
- Trực quan hóa và đánh giá mô hình toàn diện

## Các Ngân Hàng Được Phân Tích

Dự án phân tích 27 ngân hàng Việt Nam:
- ABB, ACB, BAB, BID, BVB, CTG, EIB, HDB, KLB, LPB, MBB, MSB, NAB, NVB, OCB, PGB, SGB, SHB, SSB, STB, TCB, TPB, VAB, VBB, VCB, VIB, VPB

## Cấu Trúc Dự Án

```
PRJ_GK_GPM1/
|
|-- Crawl/
|   |-- Collect_History_Price.py      # Thu thập giá cổ phiếu lịch sử
|   |-- Collect_News.py                # Thu thập tin tức từ CafeF.vn
|   |-- filter_news_by_date.py        # Lọc tin tức theo khoảng thời gian
|
|-- dataset/
|   |-- cafef_news_2020_2024.csv      # Dữ liệu tin tức
|   |-- stock_prices_bank.xlsx        # Giá cổ phiếu 27 ngân hàng
|
|-- BANKING_SECTOR_PREDICTION.ipynb   # Notebook phân tích chính
|-- stopwords.txt                      # Từ dừng tiếng Việt
|-- README.md                          # Tài liệu dự án
```

## Cài Đặt

### Yêu Cầu

Python 3.8 hoặc cao hơn.

### Cài Đặt Thư Viện

```bash
pip install pandas numpy matplotlib seaborn scikit-learn xgboost lightgbm
pip install vnstock selenium beautifulsoup4 requests textblob vaderSentiment
pip install openpyxl statsmodels
```

### Thiết Lập Bổ Sung

Để thu thập dữ liệu web với Selenium, bạn cần Chrome WebDriver:
1. Tải ChromeDriver từ https://chromedriver.chromium.org/
2. Đảm bảo ChromeDriver nằm trong PATH của hệ thống hoặc trong thư mục dự án

## Hướng Dẫn Sử Dụng

### 1. Thu Thập Dữ Liệu

#### Thu Thập Giá Cổ Phiếu Lịch Sử

```bash
cd Crawl
python Collect_History_Price.py
```

Script này thu thập giá cổ phiếu lịch sử của 27 ngân hàng Việt Nam từ 01/01/2020 đến 31/12/2024 và lưu vào `dataset/stock_prices_bank.xlsx`.

#### Thu Thập Tin Tức

```bash
python Collect_News.py
```

Script này thu thập tin tức ngân hàng và tài chính từ CafeF.vn sử dụng Selenium và lưu vào `dataset/cafef_news_bank.csv`.

**Tùy chọn cấu hình:**
- `headless`: Chạy trình duyệt ở chế độ ẩn (mặc định: True)
- `max_items`: Số lượng tin tức tối đa cần thu thập (mặc định: 2000)
- `num_threads`: Số luồng để tải nội dung song song (mặc định: 10)

#### Lọc Tin Tức Theo Khoảng Thời Gian

```bash
python filter_news_by_date.py
```

Script này lọc các bài báo theo khoảng thời gian cụ thể (01/01/2020 đến 31/12/2024) và lưu vào `dataset/cafef_news_2020_2024.csv`.

### 2. Chạy Phân Tích

Mở và chạy Jupyter notebook:

```bash
jupyter notebook BANKING_SECTOR_PREDICTION.ipynb
```

Notebook bao gồm:
1. Tải và Khám Phá Dữ Liệu
2. Tiền Xử Lý Văn Bản
3. Phân Tích Cảm Xúc
4. Trích Xuất Đặc Trưng
5. Huấn Luyện và Đánh Giá Mô Hình
6. Phân Tích Nâng Cao

## Phương Pháp Luận

### Chỉ Số Ngành Ngân Hàng

Dự án tạo Chỉ Số Ngành Ngân Hàng bằng cách:
- **Chỉ số giá**: Sử dụng giá trung vị (Mở cửa, Cao nhất, Thấp nhất, Đóng cửa) của tất cả 27 ngân hàng
- **Khối lượng**: Tổng khối lượng giao dịch của tất cả các ngân hàng
- **Lý do**: Giá trung vị giảm ảnh hưởng của các giá trị ngoại lai từ từng ngân hàng riêng lẻ

### Phân Tích Cảm Xúc

Dự án sử dụng hai phương pháp phân tích cảm xúc:
- **TextBlob**: Cung cấp điểm số cực tính và chủ quan
- **VADER**: Được tối ưu hóa cho văn bản trên mạng xã hội và tin tức

### Các Mô Hình Học Máy

Các mô hình được triển khai:
- Hồi quy tuyến tính (Linear Regression)
- Hồi quy Ridge (Ridge Regression)
- Random Forest Regressor
- Gradient Boosting Regressor
- XGBoost
- LightGBM
- ARIMA (Chuỗi thời gian)

## Nguồn Dữ Liệu

- **Tin tức**: CafeF.vn (Mục Tài chính - Ngân hàng)
- **Giá cổ phiếu**: Nguồn dữ liệu VCI qua thư viện vnstock
- **Khoảng thời gian**: 01/01/2020 đến 31/12/2024

## Các Đặc Trưng Chính Trong Dữ Liệu

### Dữ Liệu Tin Tức
- Time: Thời gian xuất bản
- Headline: Tiêu đề bài viết
- Link: URL bài viết
- content: Nội dung đầy đủ
- subtitle: Tóm tắt bài viết
- Keyword: Từ khóa/tags của bài viết

### Dữ Liệu Giá Cổ Phiếu
- Date: Ngày giao dịch
- Open: Giá mở cửa
- High: Giá cao nhất
- Low: Giá thấp nhất
- Close: Giá đóng cửa
- Volume: Khối lượng giao dịch

## Chỉ Số Đánh Giá

Các mô hình được đánh giá bằng:
- Sai số bình phương trung bình (MSE - Mean Squared Error)
- Sai số tuyệt đối trung bình (MAE - Mean Absolute Error)
- Hệ số xác định R-squared (R2 Score)
- Căn bậc hai sai số bình phương trung bình (RMSE)

## Ghi Log

Tất cả các script thu thập dữ liệu tạo các file log:
- `crawl.log`: Log thu thập tin tức
- `filter_news.log`: Log lọc dữ liệu

## Lưu Ý

- Dự án sử dụng các lệnh tương thích với Windows (PowerShell không hỗ trợ `&&`)
- Tất cả các script xử lý mã hóa văn bản tiếng Việt đúng cách cho hệ thống Windows
- Các script thu thập dữ liệu bao gồm xử lý lỗi và cơ chế thử lại
- Thu thập dữ liệu web có thời gian chờ để tôn trọng giới hạn tốc độ

## Xử Lý Sự Cố

### Vấn Đề ChromeDriver
Nếu gặp lỗi ChromeDriver:
- Đảm bảo phiên bản ChromeDriver khớp với phiên bản trình duyệt Chrome của bạn
- Kiểm tra rằng ChromeDriver có thể thực thi và nằm trong PATH

### Vấn Đề Mã Hóa
Nếu gặp lỗi mã hóa trên Windows:
- Các script đã bao gồm trình xử lý mã hóa UTF-8
- Kiểm tra rằng console của bạn hỗ trợ UTF-8 (Windows 10+)

### Giới Hạn Tốc Độ API
Nếu các lệnh gọi API vnstock thất bại:
- Script đã bao gồm logic thử lại tự động
- Giảm số lượng yêu cầu đồng thời nếu cần

## Cải Tiến Trong Tương Lai

- Thêm các mô hình học sâu (LSTM, GRU, Transformer)
- Triển khai API dự đoán thời gian thực
- Thêm nhiều nguồn tin tức cho phân tích cảm xúc
- Bao gồm các chỉ số kinh tế vĩ mô
- Phát triển dashboard tương tác cho trực quan hóa
- Thêm pipeline triển khai mô hình

## Giấy Phép

Dự án này phục vụ mục đích giáo dục và nghiên cứu.

## Đóng Góp

Rất hoan nghênh các đóng góp! Vui lòng tạo Pull Request.

## Liên Hệ

Nếu có câu hỏi hoặc phản hồi, vui lòng mở một issue trong repository của dự án.

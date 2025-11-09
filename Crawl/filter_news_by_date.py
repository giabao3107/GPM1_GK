#!/usr/bin/env python3
"""
Script lọc tin tức từ file CSV theo khoảng thời gian
==================================================

Script để lọc tin tức từ file cafef_news_bank.csv 
theo khoảng thời gian từ 1/1/2020 đến 31/12/2024

Author: Data Processing Team
Date: 2025
"""

import pandas as pd
import os
from datetime import datetime
import logging
import sys

# Thiết lập encoding cho console trên Windows
def setup_console_encoding():
    """Thiết lập encoding UTF-8 cho console"""
    try:
        if sys.platform.startswith('win'):
            import codecs
            if hasattr(sys.stdout, 'buffer'):
                sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, errors='replace')
            if hasattr(sys.stderr, 'buffer'):
                sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, errors='replace')
    except Exception:
        pass

setup_console_encoding()

# Thiết lập logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('filter_news.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class NewsDateFilter:
    """Class để lọc tin tức theo khoảng thời gian"""
    
    def __init__(self, input_file, output_dir=None):
        """
        Khởi tạo bộ lọc tin tức
        
        Args:
            input_file (str): Đường dẫn file CSV đầu vào
            output_dir (str): Thư mục lưu file kết quả (mặc định là dataset)
        """
        self.input_file = input_file
        
        # Thiết lập thư mục output
        if output_dir is None:
            self.output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset')
        else:
            self.output_dir = output_dir
            
        # Tạo thư mục nếu chưa tồn tại
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.df = None
        
    def load_data(self):
        """Đọc dữ liệu từ file CSV"""
        try:
            logger.info(f"Đang đọc dữ liệu từ {self.input_file}")
            
            # Đọc file CSV
            self.df = pd.read_csv(self.input_file, encoding='utf-8')
            
            logger.info(f"Đã đọc thành công {len(self.df)} bản ghi")
            logger.info(f"Các cột trong dữ liệu: {list(self.df.columns)}")
            
            # Kiểm tra cột Time
            if 'Time' not in self.df.columns:
                raise ValueError("Không tìm thấy cột 'Time' trong dữ liệu")
                
            return True
            
        except Exception as e:
            logger.error(f"Lỗi khi đọc dữ liệu: {e}")
            return False
    
    def convert_time_column(self):
        """Chuyển đổi cột Time sang định dạng datetime"""
        try:
            logger.info("Đang chuyển đổi cột Time sang định dạng datetime")
            
            # Chuyển đổi cột Time sang datetime
            self.df['Time'] = pd.to_datetime(self.df['Time'], errors='coerce')
            
            # Kiểm tra có giá trị NaT (Not a Time) không
            nat_count = self.df['Time'].isna().sum()
            if nat_count > 0:
                logger.warning(f"Có {nat_count} bản ghi có thời gian không hợp lệ")
                
            # Thêm cột Date để dễ lọc
            self.df['Date'] = self.df['Time'].dt.date
            
            # Hiển thị thông tin về khoảng thời gian dữ liệu
            min_date = self.df['Time'].min()
            max_date = self.df['Time'].max()
            
            logger.info(f"Khoảng thời gian dữ liệu: {min_date} đến {max_date}")
            
            return True
            
        except Exception as e:
            logger.error(f"Lỗi khi chuyển đổi cột thời gian: {e}")
            return False
    
    def filter_by_date_range(self, start_date, end_date):
        """
        Lọc dữ liệu theo khoảng thời gian
        
        Args:
            start_date (str): Ngày bắt đầu (định dạng YYYY-MM-DD)
            end_date (str): Ngày kết thúc (định dạng YYYY-MM-DD)
            
        Returns:
            pandas.DataFrame: DataFrame đã được lọc
        """
        try:
            logger.info(f"Đang lọc dữ liệu từ {start_date} đến {end_date}")
            
            # Chuyển đổi string sang datetime
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            
            # Lọc dữ liệu
            mask = (self.df['Time'] >= start_dt) & (self.df['Time'] <= end_dt)
            filtered_df = self.df[mask].copy()
            
            logger.info(f"Sau khi lọc: {len(filtered_df)} bản ghi")
            
            if len(filtered_df) > 0:
                # Thống kê theo năm
                year_counts = filtered_df['Time'].dt.year.value_counts().sort_index()
                logger.info("Phân bố theo năm:")
                for year, count in year_counts.items():
                    logger.info(f"  - Năm {year}: {count} bản ghi")
            else:
                logger.warning("Không có dữ liệu nào trong khoảng thời gian được chọn")
            
            return filtered_df
            
        except Exception as e:
            logger.error(f"Lỗi khi lọc dữ liệu: {e}")
            return pd.DataFrame()
    
    def save_filtered_data(self, filtered_df, output_filename=None):
        """
        Lưu dữ liệu đã lọc vào file CSV
        
        Args:
            filtered_df (pandas.DataFrame): DataFrame đã được lọc
            output_filename (str): Tên file output (tùy chọn)
            
        Returns:
            str: Đường dẫn file đã lưu
        """
        try:
            if output_filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_filename = f"cafef_news_filtered_{timestamp}.csv"
            
            output_path = os.path.join(self.output_dir, output_filename)
            
            # Xóa cột Date tạm thời trước khi lưu
            save_df = filtered_df.drop('Date', axis=1, errors='ignore')
            
            # Lưu file
            save_df.to_csv(output_path, index=False, encoding='utf-8-sig')
            
            logger.info(f"Đã lưu {len(save_df)} bản ghi vào {output_path}")
            
            # Thống kê chi tiết
            if len(save_df) > 0:
                logger.info("Thông tin file đã lưu:")
                logger.info(f"  - Số bản ghi: {len(save_df)}")
                logger.info(f"  - Các cột: {list(save_df.columns)}")
                logger.info(f"  - Kích thước file: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Lỗi khi lưu dữ liệu: {e}")
            return None
    
    def get_data_summary(self):
        """Hiển thị tóm tắt dữ liệu"""
        if self.df is None:
            logger.warning("Chưa có dữ liệu để hiển thị tóm tắt")
            return
        
        logger.info("=== TÓM TẮT DỮ LIỆU ===")
        logger.info(f"Tổng số bản ghi: {len(self.df)}")
        
        if 'Time' in self.df.columns:
            # Thống kê theo năm
            year_counts = self.df['Time'].dt.year.value_counts().sort_index()
            logger.info("Phân bố theo năm:")
            for year, count in year_counts.items():
                logger.info(f"  - Năm {year}: {count} bản ghi")
            
            # Thống kê theo tháng của năm gần nhất
            latest_year = self.df['Time'].dt.year.max()
            latest_year_data = self.df[self.df['Time'].dt.year == latest_year]
            month_counts = latest_year_data['Time'].dt.month.value_counts().sort_index()
            
            logger.info(f"Phân bố theo tháng năm {latest_year}:")
            for month, count in month_counts.items():
                logger.info(f"  - Tháng {month}: {count} bản ghi")
    
    def run_filter(self, start_date="2020-01-01", end_date="2024-12-31", output_filename=None):
        """
        Chạy toàn bộ quá trình lọc dữ liệu
        
        Args:
            start_date (str): Ngày bắt đầu (mặc định: 2020-01-01)
            end_date (str): Ngày kết thúc (mặc định: 2024-12-31)
            output_filename (str): Tên file output (tùy chọn)
            
        Returns:
            str: Đường dẫn file đã lưu hoặc None nếu có lỗi
        """
        try:
            logger.info("=== BẮT ĐẦU QUÁ TRÌNH LỌC DỮ LIỆU ===")
            
            # Bước 1: Đọc dữ liệu
            if not self.load_data():
                return None
            
            # Bước 2: Chuyển đổi cột thời gian
            if not self.convert_time_column():
                return None
            
            # Bước 3: Hiển thị tóm tắt dữ liệu gốc
            self.get_data_summary()
            
            # Bước 4: Lọc dữ liệu
            filtered_df = self.filter_by_date_range(start_date, end_date)
            
            if len(filtered_df) == 0:
                logger.warning("Không có dữ liệu để lưu")
                return None
            
            # Bước 5: Lưu dữ liệu đã lọc
            output_path = self.save_filtered_data(filtered_df, output_filename)
            
            logger.info("=== HOÀN THÀNH QUÁ TRÌNH LỌC DỮ LIỆU ===")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Lỗi trong quá trình lọc dữ liệu: {e}")
            return None


def main():
    """Hàm main để chạy script"""
    try:
        # Đường dẫn file đầu vào
        input_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset', 'cafef_news_bank.csv')
        
        # Kiểm tra file tồn tại
        if not os.path.exists(input_file):
            print(f"Lỗi: Không tìm thấy file {input_file}")
            return
        
        # Khởi tạo bộ lọc
        filter_tool = NewsDateFilter(input_file)
        
        # Chạy lọc dữ liệu từ 1/1/2020 đến 31/12/2024
        output_file = filter_tool.run_filter(
            start_date="2020-01-01",
            end_date="2024-12-31",
            output_filename="cafef_news_2020_2024.csv"
        )
        
        if output_file:
            print(f"\n✅ Lọc dữ liệu thành công!")
            print(f"📁 File kết quả: {output_file}")
        else:
            print("\n❌ Có lỗi xảy ra trong quá trình lọc dữ liệu")
            
    except Exception as e:
        logger.error(f"Lỗi trong main: {e}")
        print(f"❌ Có lỗi xảy ra: {e}")


if __name__ == "__main__":
    main()
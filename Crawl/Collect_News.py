#!/usr/bin/env python3
"""
CafeF News Crawler - Fixed Version
==================================

Script để crawl tin tức ngân hàng từ CafeF.vn
Phiên bản đã sửa lỗi Unicode encoding cho Windows

Author: Data Crawling Team
Date: 2025
"""

import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import logging
from datetime import datetime
import sys

# Thiết lập encoding cho console trên Windows
def setup_console_encoding():
    """Thiết lập encoding UTF-8 cho console"""
    try:
        if sys.platform.startswith('win'):
            import codecs
            # Chỉ thiết lập lại nếu chưa được thiết lập
            if hasattr(sys.stdout, 'buffer'):
                sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, errors='replace')
            if hasattr(sys.stderr, 'buffer'):
                sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, errors='replace')
    except Exception:
        # Nếu không thể thiết lập UTF-8, tiếp tục với encoding mặc định
        pass

setup_console_encoding()

# Tạo custom formatter để xử lý Unicode an toàn
class SafeFormatter(logging.Formatter):
    def format(self, record):
        try:
            return super().format(record)
        except UnicodeEncodeError:
            # Nếu gặp lỗi encoding, thay thế ký tự có vấn đề
            record.msg = str(record.msg).encode('ascii', errors='replace').decode('ascii')
            return super().format(record)

# Thiết lập logging
def setup_logging():
    """Thiết lập logging với xử lý encoding an toàn"""
    try:
        file_handler = logging.FileHandler('crawl.log', encoding='utf-8')
    except:
        file_handler = logging.FileHandler('crawl.log')
    
    console_handler = logging.StreamHandler()
    
    # Sử dụng SafeFormatter
    formatter = SafeFormatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logging.basicConfig(
        level=logging.INFO,
        handlers=[file_handler, console_handler]
    )
    
    return logging.getLogger(__name__)

logger = setup_logging()


class CafeFNewsCrawler:
    """Class để crawl tin tức từ CafeF.vn"""
    
    def __init__(self, headless=True, max_items=2000, num_threads=10):
        """
        Khởi tạo crawler
        
        Args:
            headless (bool): Chạy browser ở chế độ headless
            max_items (int): Số lượng tin tức tối đa cần crawl
            num_threads (int): Số luồng để crawl nội dung chi tiết
        """
        self.headless = headless
        self.max_items = max_items
        self.num_threads = num_threads
        self.driver = None
        self.base_url = 'https://cafef.vn'
        self.target_url = 'https://cafef.vn/tai-chinh-ngan-hang.chn'
        
        # Tạo thư mục dataset nếu chưa tồn tại
        self.dataset_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset')
        os.makedirs(self.dataset_dir, exist_ok=True)
    
    def setup_driver(self):
        """Thiết lập Selenium WebDriver"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-logging')
            chrome_options.add_argument('--log-level=3')
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_script_timeout(1000)
            logger.info("WebDriver da duoc thiet lap thanh cong")
            
        except Exception as e:
            logger.error(f"Loi khi thiet lap WebDriver: {e}")
            raise
    
    def crawl_headlines(self):
        """Crawl danh sách tin tức từ trang chính"""
        try:
            logger.info(f"Bat dau crawl tu {self.target_url}")
            self.driver.get(self.target_url)
            
            # Khởi tạo thời gian bắt đầu
            start_time = time.time()
            
            # Thực hiện vòng lặp và trích xuất dữ liệu
            for i in range(1, self.max_items):
                if i % 50 == 0:
                    end_time = time.time()
                    logger.info(f"Crawl item tu {i-50+1} den {i} trong {end_time-start_time:.2f} giay")
                    time.sleep(0.5)
                
                try:
                    # Bấm vào nút xem thêm
                    self.driver.execute_script("document.getElementsByClassName('btn-viewmore')[0].click()")
                except Exception as e:
                    logger.warning(f"Khong the click nut 'xem them' o item {i}: {e}")
                    break
            
            # Lấy các phần tử HTML
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            articles = soup.find_all('div', attrs={'class': 'tlitem'})
            
            logger.info(f"Da tim thay {len(articles)} bai viet")
            
            # Trích xuất thông tin từ các phần tử HTML
            headlines_data = []
            for i, article in enumerate(articles):
                try:
                    title_element = article.find('h3').find('a')
                    time_element = article.find('span', class_='time-ago')
                    
                    if title_element and time_element:
                        title = title_element.text.strip()
                        time_str = time_element.get('title', '')
                        link = title_element.get('href', '')
                        
                        headlines_data.append([time_str, title, link])
                    
                except Exception as e:
                    logger.warning(f"Loi khi xu ly bai viet {i}: {e}")
                    continue
            
            return headlines_data
            
        except Exception as e:
            logger.error(f"Loi khi crawl headlines: {e}")
            raise
    
    def fetch_content(self, index, url):
        """
        Lấy nội dung chi tiết của một bài viết
        
        Args:
            index (int): Index của bài viết
            url (str): URL của bài viết
            
        Returns:
            tuple: (index, (subtitle, content, keywords))
        """
        try:
            full_url = self.base_url + url if not url.startswith('http') else url
            response = requests.get(full_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                
                # Trích xuất dữ liệu từ trang
                detail_content = soup.find("div", class_="contentdetail")
                sub_title = soup.find("h2", class_="sapo")
                keywords = soup.find('div', class_='row2')
                
                # Lấy danh sách từ khóa
                keyword_list = []
                if keywords:
                    keyword_list = [kw.get_text(strip=True) for kw in keywords.find_all('a')]
                
                # Trả về kết quả
                return index, (
                    sub_title.get_text(strip=True) if sub_title else "Khong co tieu de",
                    detail_content.get_text(strip=True) if detail_content else "Khong co thong tin",
                    ', '.join(keyword_list)
                )
            else:
                logger.warning(f"Khong the truy cap {full_url}: Ma trang thai {response.status_code}")
                return index, ("Loi truy cap", "Loi truy cap", "")
                
        except Exception as e:
            logger.warning(f"Loi khi xu ly {url}: {e}")
            return index, ("Loi xu ly", "Loi xu ly", "")
    
    def crawl_detailed_content(self, headlines_data):
        """
        Crawl nội dung chi tiết cho tất cả bài viết
        
        Args:
            headlines_data (list): Danh sách dữ liệu headlines
            
        Returns:
            pandas.DataFrame: DataFrame chứa dữ liệu đầy đủ
        """
        try:
            # Tạo DataFrame từ headlines
            df = pd.DataFrame(headlines_data, columns=['Time', 'Headline', 'Link'])
            
            # Thêm cột đầy đủ URL
            df['Link'] = df['Link'].apply(lambda x: self.base_url + x if not x.startswith('http') else x)
            
            # Khởi tạo các cột mới
            df['content'] = ""
            df['subtitle'] = ""
            df['Keyword'] = ""
            
            logger.info(f"Bat dau crawl noi dung chi tiet cho {len(df)} bai viet voi {self.num_threads} luong")
            
            # Sử dụng ThreadPoolExecutor để crawl đa luồng
            with ThreadPoolExecutor(max_workers=self.num_threads) as executor:
                future_to_index = {
                    executor.submit(self.fetch_content, index, row['Link']): index 
                    for index, row in df.iterrows()
                }
                
                completed_count = 0
                for future in as_completed(future_to_index):
                    index, (subtitle, content, keywords) = future.result()
                    df.at[index, 'subtitle'] = subtitle
                    df.at[index, 'content'] = content
                    df.at[index, 'Keyword'] = keywords
                    
                    completed_count += 1
                    if completed_count % 100 == 0:
                        logger.info(f"Da hoan thanh {completed_count}/{len(df)} bai viet")
            
            logger.info("Hoan thanh crawl noi dung chi tiet!")
            return df
            
        except Exception as e:
            logger.error(f"Loi khi crawl detailed content: {e}")
            raise
    
    def save_data(self, df, filename=None):
        """
        Lưu dữ liệu vào file CSV
        
        Args:
            df (pandas.DataFrame): DataFrame chứa dữ liệu
            filename (str): Tên file (tùy chọn)
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"cafef_news_bank_{timestamp}.csv"
            
            filepath = os.path.join(self.dataset_dir, filename)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            
            logger.info(f"Da luu {len(df)} bai viet vao {filepath}")
            logger.info(f"Thong tin du lieu:")
            logger.info(f"- So bai viet: {len(df)}")
            logger.info(f"- Cac cot: {list(df.columns)}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"Loi khi luu du lieu: {e}")
            raise
    
    def cleanup(self):
        """Dọn dẹp tài nguyên"""
        if self.driver:
            self.driver.quit()
            logger.info("Da dong WebDriver")
    
    def run(self, output_filename=None):
        """
        Chạy toàn bộ quá trình crawl
        
        Args:
            output_filename (str): Tên file output (tùy chọn)
            
        Returns:
            str: Đường dẫn file đã lưu
        """
        try:
            logger.info("Bat dau qua trinh crawl du lieu CafeF")
            
            # Thiết lập driver
            self.setup_driver()
            
            # Crawl headlines
            headlines_data = self.crawl_headlines()
            
            # Crawl nội dung chi tiết
            df = self.crawl_detailed_content(headlines_data)
            
            # Lưu dữ liệu
            filepath = self.save_data(df, output_filename)
            
            return filepath
            
        except Exception as e:
            logger.error(f"Loi trong qua trinh crawl: {e}")
            raise
        finally:
            self.cleanup()


def main():
    """Hàm main để chạy script"""
    try:
        # Khởi tạo crawler
        crawler = CafeFNewsCrawler(
            headless=True,  # Chạy ở chế độ headless
            max_items=2000,  # Số lượng tin tức tối đa
            num_threads=10   # Số luồng crawl nội dung
        )
        
        # Chạy crawler
        output_file = crawler.run("cafef_news_bank.csv")
        
        print(f"Crawl hoan thanh! Du lieu da duoc luu tai: {output_file}")
        
    except Exception as e:
        logger.error(f"Loi trong main: {e}")
        print(f"Co loi xay ra: {e}")


if __name__ == "__main__":
    main()
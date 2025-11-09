#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stock Price Data Collection Script
Converted from getprice.ipynb

This script collects historical stock price data for Vietnamese bank stocks
using the vnstock library and saves the data to Excel files in the dataset folder.

Date range: 2020-01-01 to 2024-12-31
"""

import pandas as pd
from vnstock import Vnstock
from datetime import datetime
import os

def main():
    """Main function to collect and save stock price data"""
    
    # Khởi tạo đối tượng Vnstock
    vn = Vnstock(source='VCI')
    
    # Danh sách các mã cổ phiếu
    symbols = [
        'ABB', 'ACB', 'BAB', 'BID', 'BVB', 'CTG', 'EIB', 'HDB', 'KLB',
        'LPB', 'MBB', 'MSB', 'NAB', 'NVB', 'OCB', 'PGB', 'SGB', 'SHB',
        'SSB', 'STB', 'TCB', 'TPB', 'VAB', 'VBB', 'VCB', 'VIB', 'VPB'
    ]
    
    # Tạo dictionary để lưu dữ liệu từng mã
    price_data = {}
    
    # Thiết lập ngày bắt đầu và kết thúc
    start_date = '2020-01-01'
    end_date = '2024-12-31'
    
    print(f"Bắt đầu thu thập dữ liệu giá cổ phiếu từ {start_date} đến {end_date}")
    print(f"Tổng số mã cổ phiếu: {len(symbols)}")
    print("-" * 60)
    
    # Vòng lặp lấy dữ liệu từng cổ phiếu
    for i, symbol in enumerate(symbols, 1):
        try:
            print(f"[{i}/{len(symbols)}] Đang lấy giá lịch sử của {symbol} ...")
            stock = vn.stock(symbol=symbol)
            df = stock.quote.history(start=start_date, end=end_date, interval='1D')
            price_data[symbol] = df
            print(f"    ✓ Thành công: {len(df)} bản ghi")
        except Exception as e:
            print(f"    ✗ Lỗi khi lấy dữ liệu {symbol}: {str(e)}")
            continue
    
    # Tạo thư mục dataset nếu chưa tồn tại
    dataset_dir = 'dataset'
    if not os.path.exists(dataset_dir):
        os.makedirs(dataset_dir)
        print(f"\nĐã tạo thư mục: {dataset_dir}")
    
    # Lưu ra file Excel trong thư mục dataset
    output_path = os.path.join(dataset_dir, 'stock_prices_bank.xlsx')
    
    print(f"\nĐang lưu dữ liệu vào file: {output_path}")
    
    try:
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for symbol, df in price_data.items():
                if not df.empty:
                    df.to_excel(writer, sheet_name=symbol, index=False)
                    print(f"    ✓ Đã lưu {symbol}: {len(df)} bản ghi")
                else:
                    print(f"    ⚠ Bỏ qua {symbol}: Không có dữ liệu")
        
        print(f"\n🎉 Hoàn thành! Đã lưu dữ liệu giá cổ phiếu vào: {output_path}")
        print(f"Tổng số mã đã xử lý thành công: {len([s for s in price_data.keys() if not price_data[s].empty])}")
        
    except Exception as e:
        print(f"\n❌ Lỗi khi lưu file: {str(e)}")

if __name__ == "__main__":
    main()
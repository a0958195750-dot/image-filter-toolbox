# 影像濾鏡工具箱 (Image Filter Toolbox)

數位影像處理期末作業｜使用 Streamlit + OpenCV 實作的線上影像處理小程式。

## 程式執行網址
**https://image-filter-toolbox.streamlit.app/**

> 請將上面的網址換成你自己的 Streamlit App 網址

## 功能介紹

本程式提供以下影像處理功能：

1. **灰階轉換**
2. **高斯模糊**（可調整 Kernel Size）
3. **Canny 邊緣偵測**（可調整高低閾值）
4. **二值化**（可調整閾值）
5. **亮度 / 對比度調整**
6. **銳化**
7. **直方圖均衡化**

### 主要特色
- 支援上傳自己的圖片
- 即時調整參數並預覽結果
- 處理前與處理後對照顯示
- 可下載處理後的圖片
- 介面簡潔，操作直覺

## 操作方式

1. 開啟上方執行網址
2. 在左側上傳圖片（支援 JPG、PNG、BMP、WebP）
3. 選擇想要使用的濾鏡
4. 調整對應的參數滑桿
5. 右側即可看到處理前後對照
6. 需要時可點擊下載按鈕儲存結果

## 使用技術

- **前端與介面**：Streamlit
- **影像處理**：OpenCV (`opencv-python-headless`)
- **數值運算**：NumPy
- **圖片處理**：Pillow
- **部署平台**：Streamlit Community Cloud

## 本機執行方式

```bash
pip install -r requirements.txt
streamlit run app.py

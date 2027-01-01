import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io

# 頁面設定
st.set_page_config(
    page_title="影像濾鏡工具箱",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ 影像濾鏡工具箱")
st.markdown("數位影像處理期末作業｜上傳圖片後選擇濾鏡與參數，即可即時預覽處理結果。")

# 側邊欄
st.sidebar.header("設定")

# 上傳圖片
uploaded_file = st.sidebar.file_uploader(
    "上傳圖片",
    type=["jpg", "jpeg", "png", "bmp", "webp"],
    help="支援 JPG、PNG、BMP、WebP"
)

# 選擇濾鏡
filter_type = st.sidebar.selectbox(
    "選擇濾鏡",
    [
        "原始影像",
        "灰階",
        "高斯模糊",
        "Canny 邊緣偵測",
        "二值化",
        "亮度 / 對比度",
        "銳化",
        "直方圖均衡化"
    ]
)

# 根據濾鏡顯示對應參數
params = {}

if filter_type == "高斯模糊":
    params["ksize"] = st.sidebar.slider("模糊程度 (Kernel Size)", 1, 31, 5, step=2)
elif filter_type == "Canny 邊緣偵測":
    params["threshold1"] = st.sidebar.slider("低閾值", 0, 255, 50)
    params["threshold2"] = st.sidebar.slider("高閾值", 0, 255, 150)
elif filter_type == "二值化":
    params["thresh"] = st.sidebar.slider("閾值", 0, 255, 127)
    params["maxval"] = st.sidebar.slider("最大值", 0, 255, 255)
elif filter_type == "亮度 / 對比度":
    params["alpha"] = st.sidebar.slider("對比度 (alpha)", 0.5, 3.0, 1.0, 0.1)
    params["beta"] = st.sidebar.slider("亮度 (beta)", -100, 100, 0)

# 處理函式
def process_image(img_bgr, filter_type, params):
    if filter_type == "原始影像":
        return img_bgr

    elif filter_type == "灰階":
        return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    elif filter_type == "高斯模糊":
        ksize = params["ksize"]
        if ksize % 2 == 0:
            ksize += 1
        return cv2.GaussianBlur(img_bgr, (ksize, ksize), 0)

    elif filter_type == "Canny 邊緣偵測":
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        return cv2.Canny(gray, params["threshold1"], params["threshold2"])

    elif filter_type == "二值化":
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, params["thresh"], params["maxval"], cv2.THRESH_BINARY)
        return binary

    elif filter_type == "亮度 / 對比度":
        return cv2.convertScaleAbs(img_bgr, alpha=params["alpha"], beta=params["beta"])

    elif filter_type == "銳化":
        kernel = np.array([
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0]
        ])
        return cv2.filter2D(img_bgr, -1, kernel)

    elif filter_type == "直方圖均衡化":
        # 對 YUV 的 Y 通道做均衡化，保持色彩
        img_yuv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YUV)
        img_yuv[:, :, 0] = cv2.equalizeHist(img_yuv[:, :, 0])
        return cv2.cvtColor(img_yuv, cv2.COLOR_YUV2BGR)

    return img_bgr

# 主畫面
if uploaded_file is not None:
    try:
        # 讀取圖片
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if img_bgr is None:
            st.error("無法讀取圖片，請確認檔案格式是否正確。")
        else:
            # 處理
            result = process_image(img_bgr, filter_type, params)

            # 顯示
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("原始影像")
                st.image(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

            with col2:
                st.subheader(f"處理後｜{filter_type}")
                if len(result.shape) == 2:  # 灰階或邊緣圖
                    st.image(result, use_container_width=True, clamp=True)
                else:
                    st.image(cv2.cvtColor(result, cv2.COLOR_BGR2RGB), use_container_width=True)

            # 下載按鈕
            if len(result.shape) == 2:
                result_rgb = result
                is_success, buffer = cv2.imencode(".png", result)
            else:
                result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
                is_success, buffer = cv2.imencode(".png", result)

            if is_success:
                st.download_button(
                    label="⬇️ 下載處理後圖片 (PNG)",
                    data=buffer.tobytes(),
                    file_name=f"processed_{filter_type}.png",
                    mime="image/png"
                )

            # 簡單說明目前使用的技術
            with st.expander("本次使用的影像處理原理簡述"):
                if filter_type == "灰階":
                    st.write("使用 `cv2.cvtColor` 將 BGR 轉換為單通道灰階影像。")
                elif filter_type == "高斯模糊":
                    st.write("使用高斯核進行平滑，可有效降低高頻雜訊，kernel 越大模糊越明顯。")
                elif filter_type == "Canny 邊緣偵測":
                    st.write("經典的多階段邊緣偵測演算法，包含高斯平滑、梯度計算、非極大值抑制與雙閾值連接。")
                elif filter_type == "二值化":
                    st.write("根據設定的閾值，將像素分為黑白兩類，常用於文件掃描或前景分離。")
                elif filter_type == "亮度 / 對比度":
                    st.write("使用線性轉換 `g(x) = α·f(x) + β`，α 控制對比度，β 控制亮度。")
                elif filter_type == "銳化":
                    st.write("使用拉普拉斯核強調邊緣，使影像看起來更清晰。")
                elif filter_type == "直方圖均衡化":
                    st.write("重新分配像素強度分布，提升整體對比度，特別適合曝光不足的影像。")

    except Exception as e:
        st.error(f"處理過程發生錯誤：{e}")

else:
    st.info("請從左側上傳一張圖片開始使用。")
    st.markdown("""
    ### 使用說明
    1. 在左側上傳圖片
    2. 選擇想要的濾鏡
    3. 調整參數（有參數的濾鏡會出現滑桿）
    4. 右側即時顯示處理前後對照
    5. 可下載處理後的結果
    """)

# 頁腳
st.markdown("---")
st.caption("數位影像處理期末作業｜使用 Streamlit + OpenCV 實作")
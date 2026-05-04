import streamlit as st                   # 這是你的網頁建築師。負責把程式碼變成網頁上的按鈕、標題和佈局。
import requests                          # 這是你的外送員。把最新的氣象資料「抓回來」。
import pandas as pd                      # 這是你的會計師。處理表格資料。
import plotly.express as px              # 這是你的統計插畫家。負責把整理好的數字畫成漂亮的、可互動的折線圖或柱狀圖。
import plotly.graph_objects as go        # 這是你的統計插畫家。用來畫進階圖表的基礎
from plotly.subplots import make_subplots  # 關鍵：用來開啟「雙座標軸」功能
from io import BytesIO                   #這是你的暫存口袋。當你要產生 Excel 檔案供人下載時，它會在電腦記憶體裡開一個小空間，先把檔案資料「暫存在這」，讓網頁能順利傳輸給使用者，而不用真的在你的硬碟裡留下一堆暫存檔。

# 1. 網頁基礎設定
st.set_page_config(page_title="光復工程部行動戰情室", layout="wide")
st.title("‼️ 光復工程部行動戰情室 ‼️")
st.title("☀️ 工研院光復院區 15 天天氣預測站")
st.markdown("只要輸入座標（緯度與經度），就能取得 Open-Meteo 的即時預報。")

# 2. 側邊欄：讓使用者輸入座標
with st.sidebar:
    st.header("📍 座標輸入")
    lat = st.number_input("緯度 (Latitude)", value=24.7986, min_value=-90.0, max_value=90.0, step=0.01)
    lon = st.number_input("經度 (Longitude)", value=120.9869, min_value=-180.0, max_value=180.0, step=0.01)
    st.info("提示：工研院光復院區大約是 24.7986, 120.9869")

# 3. 取得氣象資料 (15 天預報)
def get_weather_data(lat, lon):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,relative_humidity_2m_max&timezone=auto&forecast_days=15"
    try:
        r = requests.get(url)
        return r.json()
    except:
        return None

# --- 新增：使用 openpyxl 產生 Excel 檔案的函式 ---
def convert_df_to_excel(df):
    output = BytesIO()   # 這裡指定使用 openpyxl 引擎
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='15天預報數據')
    return output.getvalue()

# 4. 顯示結果
data = get_weather_data(lat, lon)

if data and "daily" in data:
    df = pd.DataFrame({ "日期": data["daily"]["time"],
                       "最高溫(°C)": data["daily"]["temperature_2m_max"],
                       "最低溫(°C)": data["daily"]["temperature_2m_min"],
                       "最大相對濕度(%)": data["daily"]["relative_humidity_2m_max"],
                       "降雨機率(%)": data["daily"]["precipitation_probability_max"],
                       "降雨量(mm)": data["daily"]["precipitation_sum"]})
    # --- 新增：下載按鈕 ---
    excel_data = convert_df_to_excel(df)
    st.download_button(
        label="📥 下載 15 天天氣預報 Excel 檔",
        data=excel_data,
        file_name=f'ITRI_Weather_{lat}_{lon}.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    # A. 氣溫趨勢圖
    st.subheader("🌡️ 氣溫及相對濕度複合趨勢圖")
    fig_temp = make_subplots(specs=[[{"secondary_y": True}]])    # 建立具有雙 Y 軸的畫布
    fig_temp.add_trace(go.Scatter(x=df["日期"], y=df["最高溫(°C)"], name="最高溫度(°C)", mode='lines+markers', line=dict(color="#FF4B4B", width=3)),secondary_y=False,) #加入最高溫折線 (對齊左軸)
    fig_temp.add_trace(go.Scatter(x=df["日期"], y=df["最低溫(°C)"], name="最低溫度(°C)", mode='lines+markers', line=dict(color="#1C83E1", width=3)),secondary_y=False,) #加入最低溫折線 (對齊左軸)
    fig_temp.add_trace(go.Scatter(x=df["日期"], y=df["最大相對濕度(%)"], name="最大相對濕度(%)", mode='lines+markers', line=dict(color="#00177E", width=3)),secondary_y=True,) #加入最高相對濕度折線 (對齊右軸)
    max_temp = df["最高溫(°C)"].max()   # 最高溫放置於暫存器 max_temp
    min_temp = df["最低溫(°C)"].min()   # 最低溫放置於暫存器 min_temp
    min_hum=df["最大相對濕度(%)"].min()   # 最大相對濕度最低值放置於暫存器 min_hum 
    fig_temp.update_yaxes(title_text="溫度 (°C)",range=[min_temp - 5, max_temp + 5], secondary_y=False,showgrid=True,gridwidth=1)      # Y軸範圍設定於最低溫-5度~最高溫+5度
    fig_temp.update_yaxes(title_text="相對濕度 (RH%)",range=[min_hum-10,100], secondary_y=True,showgrid=True,gridwidth=1,griddash='dot')
    fig_temp.update_traces(line=dict(width=3))
    fig_temp.update_layout(hovermode="x unified",legend_title_text="氣溫類別") # 滑鼠指到日期時同時顯示高低溫數值
    st.plotly_chart(fig_temp, use_container_width=True)
    
    
    
    
    #st.subheader("🌡️ 氣溫趨勢圖")
    #fig_temp = px.line(df, x="日期", y=["最高溫(°C)", "最低溫(°C)"],title=f"座標 ({lat}, {lon}) 未來 15 天氣溫趨勢",
    #              markers=True,color_discrete_map={"最高溫(°C)": "#FF4B4B",  # 強烈紅
    #                                               "最低溫(°C)": "#1C83E1" })  # 專業藍
    #max_temp = df["最高溫(°C)"].max()   # 最高溫放置於暫存器 max_temp
    #min_temp = df["最低溫(°C)"].min()   # 最低溫放置於暫存器 min_temp
    #fig_temp.update_yaxes(range=[min_temp - 5, max_temp + 5])      # Y軸範圍設定於最低溫-5度~最高溫+5度
    #fig_temp.update_traces(line=dict(width=3))
    #fig_temp.update_layout(hovermode="x unified",legend_title_text="氣溫類別") # 滑鼠指到日期時同時顯示高低溫數值
    #st.plotly_chart(fig_temp, use_container_width=True)

    # B. 降雨機率及降雨量複合趨勢圖
    st.subheader("💧 降雨機率及降雨量複合趨勢圖")
    fig_prec = make_subplots(specs=[[{"secondary_y": True}]]) # 建立具有雙 Y 軸的畫布
    fig_prec.add_trace(go.Scatter(x=df["日期"], y=df["降雨機率(%)"], name="降雨機率(%)", mode='lines+markers', line=dict(color="#1C83E1", width=3)),secondary_y=False,) #加入降雨機率折線 (對齊左軸)
    fig_prec.add_trace(go.Bar(x=df["日期"], y=df["降雨量(mm)"], name="降雨量(mm)", marker_color="rgba(00, 23, 126, 0.3)"),secondary_y=True,) #加入降雨量長條圖(對齊右軸)，半透明藍色避免遮擋
    fig_prec.update_layout(title_text=f"座標 ({lat}, {lon}) 相對濕度與降雨量複合趨勢",hovermode="x unified")
    min_prec=df["降雨機率(%)"].min()   # 降雨機率最小值放置於暫存器 min_prec
    max_rain=df["降雨量(mm)"].max()      # 最高降雨量放置於暫存器 max_rain
    fig_prec.update_yaxes(title_text="降雨機率(%)",range=[min_prec-10,100], secondary_y=False,showgrid=True,gridwidth=1)
    fig_prec.update_yaxes(title_text="降雨量 (mm)",range=[0,max_rain+10], secondary_y=True,showgrid=True,gridwidth=1,griddash='dot')
    st.plotly_chart(fig_prec, use_container_width=True)


    # C. 顯示數據表格
    st.subheader("📊 詳細預報數據")
    st.dataframe(df, use_container_width=True)
else:
    st.error("連線失敗或找不到該位置的資料。")

st.title("⚡ 工研院光復院區電力系統")



st.title("⚡ 工研院光復院區空調系統")



st.title("⚡ 工研院光復院區給排水系統")
import streamlit as st
import requests
import jdatetime
import datetime
import json

# --- دیکشنری جامع کدهای آب و هوا (شامل آفتابی، ابری، بارانی و...) ---
WMO_CODES = {
    0: "آفتابی",
    1: "نیمه ابری", 2: "ابری", 3: "ابری تاریک",
    45: "مه", 48: "مه یخ‌زده",
    51: "نم‌نم باران سبک", 53: "نم‌نم باران متوسط", 55: "نم‌نم باران شدید",
    61: "باران سبک", 63: "باران متوسط", 65: "باران شدید",
    66: "باران یخ زده سبک", 67: "باران یخ زده شدید",
    71: "برف سبک", 73: "برف متوسط", 75: "برف شدید", 77: "دانه های برف",
    80: "رگبار باران سبک", 81: "رگبار باران متوسط", 82: "رگبار باران شدید",
    85: "رگبار برف سبک", 86: "رگبار برف شدید",
    95: "رعد و برق", 96: "رعد و برق با تگرگ", 99: "رعد و برق شدید با تگرگ"
}

# --- دیکشنری ایموجی‌های آب و هوا ---
WMO_EMOJIS = {
    0: "☀️", 1: "🌤️", 2: "☁️", 3: "☁️",
    45: "🌫️", 48: "🌫️",
    51: "🌦️", 53: "🌦️", 55: "🌦️",
    61: "🌧️", 63: "🌧️", 65: "🌧️", 66: "🌧️", 67: "🌧️",
    71: "❄️", 73: "❄️", 75: "❄️", 77: "❄️",
    80: "🌦️", 81: "🌦️", 82: "🌦️",
    85: "🌨️", 86: "🌨️",
    95: "⛈️", 96: "⛈️", 99: "⛈️"
}

@st.cache_data(ttl=600)
def fetch_weather_data(lat, lon):
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max,relative_humidity_2m_mean,weather_code,rain_sum,snowfall_sum",
        "forecast_days": 7,
        "timezone": "auto"
    }
    response = requests.get(weather_url, params=weather_params, timeout=15)
    response.raise_for_status()
    return response.json()

# --- تنظیمات صفحه ---
st.set_page_config(page_title='پیش‌بینی آب و هوا', page_icon="🌤️", layout="wide")

# --- مقداردهی اولیه به حافظه برنامه ---
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = None
if 'full_name' not in st.session_state:
    st.session_state.full_name = ""

# --- سایدبار ---
with st.sidebar:
    st.header("تنظیمات")
    theme_choice = st.radio("حالت نمایش", ["روشن (Day)", "تاریک (Night)"])
    
    if theme_choice == "تاریک (Night)":
        st.session_state.theme = 'dark'
    else:
        st.session_state.theme = 'light'

    st.markdown("---")
    st.subheader("طرح پس‌زمینه")
    bg_choice = st.radio("انتخاب طرح:", ["ساده", "ویژه"])

    st.markdown("---")
    # --- تغییر جدید: فقط در حالت ویژه گزینه‌های نمودار را نشان بده ---
    if bg_choice == "ویژه":
        chart_choice = st.radio(
            "📊 انتخاب نمودار:", 
            ["هیچ‌کدام", "دمـا", "احتمال بارش", "سرعت باد", "همه نمودارها"]
        )
    else:
        chart_choice = "هیچ‌کدام"
        st.info("💡 در حالت «ویژه» می‌توانید نمودارها را فعال کنید.")

# --- اعمال CSS برای تم تاریک (قهوه‌ای) ---
if st.session_state.theme == 'dark':
    st.markdown("""
    <style>
    .stApp { background-color: #3e2723 !important; }
    header[data-testid="stHeader"] { background-color: #3e2723 !important; }
    [data-testid="stSidebar"] { background-color: #2d1c19 !important; }
    h1, h2, h3, h4, h5, h6, p, label, span, small { color: #ffccbc !important; }
    .stTable { background-color: #3e2723 !important; }
    .stTable th { background-color: #4e342e !important; color: #ffccbc !important; border: 1px solid #5d4037 !important; }
    .stTable td { background-color: #2d1c19 !important; color: #ffccbc !important; border: 1px solid #5d4037 !important; }
    .stButton>button { background-color: #4e342e !important; color: #ffccbc !important; border: 1px solid #8d6e63 !important; }
    div[data-baseweb="select"] > div { background-color: #d7ccc8 !important; border: 1px solid #8d6e63 !important; }
    div[data-baseweb="select"] span, div[data-baseweb="select"] input { color: #000000 !important; }
    ul[data-testid="stSelectboxVirtualDropdown"] { background-color: #d7ccc8 !important; }
    ul[data-testid="stSelectboxVirtualDropdown"] li { background-color: #d7ccc8 !important; color: #000000 !important; }
    ul[data-testid="stSelectboxVirtualDropdown"] li:hover { background-color: #bcaaa4 !important; }
    div[data-testid="stAlert"], div[role="alert"] { background-color: #d7ccc8 !important; border: 1px solid #8d6e63 !important; }
    div[data-testid="stAlert"] *, div[role="alert"] * { color: #000000 !important; fill: #000000 !important; }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    h1, h2, h3, h4, h5, h6, p, span, div, label, .stMarkdown { color: #000000 !important; }
    </style>
    """, unsafe_allow_html=True)

# --- هدر و انتخاب شهر ---
st.title("🌤️ برنامه پیش‌بینی آب و هوا")
st.markdown("شهر مورد نظر خود را انتخاب کنید تا پیش‌بینی ۷ روزه را ببینید.")

city_map = {
    "یزد": {"en": "Yazd", "lat": 31.89, "lon": 54.36},
    "تفت": {"en": "Taft", "lat": 31.74, "lon": 54.20},
    "مهریز": {"en": "Mehriz", "lat": 31.59, "lon": 54.34},
    "اردکان": {"en": "Ardekan", "lat": 32.31, "lon": 54.01},
    "میبد": {"en": "Meybod", "lat": 32.25, "lon": 54.01},
    "بافق": {"en": "Bafgh", "lat": 31.60, "lon": 55.40},
    "بهاباد": {"en": "Bahabad", "lat": 31.87, "lon": 56.02},
    "هرات": {"en": "Herat", "lat": 34.35, "lon": 62.20},
    "مروست": {"en": "Marvast", "lat": 30.47, "lon": 54.20},
    "ابرکوه": {"en": "Abarkuh", "lat": 31.12, "lon": 53.28},
    "اشکذر": {"en": "Ashkezar", "lat": 32.00, "lon": 53.67},
    "خاتم": {"en": "Khatam", "lat": 30.38, "lon": 54.20},
    "عقدا": {"en": "Aqda", "lat": 32.44, "lon": 53.63},
    "نیر": {"en": "Nir", "lat": 31.48, "lon": 54.12},
    "خضرآباد": {"en": "Khezrabad", "lat": 31.87, "lon": 53.95},
    "ندوشن": {"en": "Zarch", "lat": 31.99, "lon": 54.24},
    "خویدک": {"en": "Khavidak", "lat": 31.80, "lon": 54.51}
}

selected_city_fa = st.selectbox("📍 انتخاب شهر:", list(city_map.keys()))
city_info = city_map[selected_city_fa]

# --- دکمه دریافت اطلاعات ---
if st.button("دریافت پیش‌بینی"):
    if bg_choice == "ویژه":
        st.markdown("<style>.stApp { filter: blur(4px); }</style>", unsafe_allow_html=True)

    with st.spinner("در حال دریافت اطلاعات..."):
        try:
            # ۱. دریافت مختصات
            if "lat" in city_info:
                lat, lon = city_info["lat"], city_info["lon"]
                full_name = selected_city_fa
            else:
                geo_url = "https://geocoding-api.open-meteo.com/v1/search"
                geo_params = {"name": city_info["en"], "count": 1, "language": "fa", "format": "json"}
                geo_response = requests.get(geo_url, params=geo_params, timeout=10)
                geo_response.raise_for_status()
                geo_data = geo_response.json()

                if "results" not in geo_data or len(geo_data["results"]) == 0:
                    st.error(f"شهر '{selected_city_fa}' پیدا نشد.")
                    st.stop()

                loc = geo_data["results"][0]
                lat, lon = loc["latitude"], loc["longitude"]
                full_name = selected_city_fa
        
            data = fetch_weather_data(lat, lon)
            st.markdown("<style>.stApp { filter: none; }</style>", unsafe_allow_html=True)

            # ۲. پردازش داده‌ها
            daily = data["daily"]
            week_days_map = {
                0: "دوشنبه", 1: "سه‌شنبه", 2: "چهارشنبه", 3: "پنج‌شنبه", 4: "جمعه", 5: "شنبه", 6: "یک‌شنبه"
            }

            rows = []
            for i in range(len(daily["time"])):
                gregorian_date = datetime.datetime.strptime(daily["time"][i], "%Y-%m-%d").date()
                jalali_date = jdatetime.date.fromgregorian(date=gregorian_date)                
                day_of_week = week_days_map[gregorian_date.weekday()]
                
                # دریافت کد و ایموجی
                wmo_code = daily["weather_code"][i]
                weather_text = WMO_CODES.get(wmo_code, "نامشخص")
                weather_emoji = WMO_EMOJIS.get(wmo_code, "")
                
                # ترکیب ایموجی و متن
                precipitation_type = f"{weather_emoji} {weather_text}"

                rows.append({
                    "(شمسی)تاریخ": jalali_date.strftime("%Y/%m/%d"),
                    "روز هفته": day_of_week,
                    "نوع بارش": precipitation_type,
                    "باران (mm)": daily["rain_sum"][i],
                    "برف (cm)": daily["snowfall_sum"][i],
                    "حداکثر دما (°C)": daily["temperature_2m_max"][i],
                    "حداقل دما (°C)": daily["temperature_2m_min"][i],
                    "احتمال بارش (%)": daily["precipitation_probability_max"][i],
                    "سرعت باد (km/h)": daily["wind_speed_10m_max"][i],
                    "رطوبت (%)": daily["relative_humidity_2m_mean"][i]
                })

            st.session_state.weather_data = rows
            st.session_state.full_name = full_name

        except requests.exceptions.RequestException as e:
            st.markdown("<style>.stApp { filter: none; }</style>", unsafe_allow_html=True)
            st.error(f"خطا در ارتباط با سرور: {e}")
            st.session_state.weather_data = None

        except KeyError as e:
            st.markdown("<style>.stApp { filter: none; }</style>", unsafe_allow_html=True)
            st.error(f"خطا در ساختار داده‌های دریافتی (کلید {e} یافت نشد).")
            st.session_state.weather_data = None

# --- بخش نمایش اطلاعات (بیرون از دکمه) ---
if st.session_state.weather_data:
    rows = st.session_state.weather_data
    full_name = st.session_state.full_name

    st.success(f"پیش‌بینی برای {full_name} دریافت شد.")

    # --- ۱. جدول چرخیده ---
    st.write("### پیش‌بینی ۷ روزه")
    
    metrics = ["نوع بارش", "باران (mm)", "برف (cm)", "حداکثر دما (°C)", "حداقل دما (°C)", "احتمال بارش (%)", "سرعت باد (km/h)", "رطوبت (%)"]
    
    transposed_data = {"مشخصه": metrics}
    for row in rows:
        col_name = f"{row['روز هفته']}\n({row['(شمسی)تاریخ']})"
        transposed_data[col_name] = [row[m] for m in metrics]

    st.table(transposed_data)

    # --- ۲. رسم نمودارها (فقط در حالت ویژه) ---
    if bg_choice == "ویژه" and chart_choice != "هیچ‌کدام":
        st.write("---")
        st.write("### 📊 نمودارهای پیش‌بینی")
        
        dates = [row["(شمسی)تاریخ"] for row in rows]
        temp_max = [row["حداکثر دما (°C)"] for row in rows]
        temp_min = [row["حداقل دما (°C)"] for row in rows]
        rain = [row["احتمال بارش (%)"] for row in rows]
        wind = [row["سرعت باد (km/h)"] for row in rows]
        
        if chart_choice in ["دمـا", "همه نمودارها"]:
            st.write("#### 🌡️ دما (حداکثر و حداقل)")
            st.line_chart({"تاریخ": dates, "حداکثر": temp_max, "حداقل": temp_min}, x="تاریخ")
        
        if chart_choice in ["احتمال بارش", "همه نمودارها"]:
            st.write("#### 🌧️ احتمال بارش")
            st.bar_chart({"تاریخ": dates, "احتمال بارش (%)": rain}, x="تاریخ")
        
        if chart_choice in ["سرعت باد", "همه نمودارها"]:
            st.write("#### 💨 سرعت باد")
            st.line_chart({"تاریخ": dates, "سرعت باد": wind}, x="تاریخ")
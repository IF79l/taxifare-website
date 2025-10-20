import streamlit as st
import requests
import datetime
import pandas as pd

# -----------------------------------
# ⚙️ إعداد الصفحة والواجهة (Theme & Layout)
# -----------------------------------

st.set_page_config(
    page_title="NYC Taxi Fare Estimator",
    page_icon="🚕",
    layout="wide", # استخدام تخطيط واسع لزيادة المساحة
)

# العنوان والوصف
st.title("🚕 New York City Taxi Fare Estimator")

st.markdown(
    """
    **Welcome!** Enter your ride details below to get an instant fare prediction from the machine learning model.
    """
)

st.divider()

# -----------------------------------
# 🗺️ مُدخلات الرحلة
# -----------------------------------

# استخدام الأعمدة لتقسيم المدخلات إلى قسمين (البيانات الزمنية vs. الموقع)
col_input, col_map = st.columns([1, 1.5]) # عمود أصغر للمدخلات وعمود أكبر للخريطة

with col_input:
    with st.container(border=True):
        st.header("1️⃣ Ride Parameters")

        # التاريخ والوقت
        st.subheader("🗓️ Date & Time")
        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input("Date", value=datetime.date.today())

        with col2:
            time = st.time_input("Time", value=datetime.datetime.now().time())

        pickup_datetime = f'{date} {time}'

        # إحداثيات الموقع الافتراضية
        default_pickup_lon = -73.9870
        default_pickup_lat = 40.7617
        default_dropoff_lon = -73.9780
        default_dropoff_lat = 40.7614

        # الموقع
        st.subheader("📍 Location Details")

        col3, col4 = st.columns(2)
        with col3:
            pickup_longitude = st.number_input("Pickup Longitude (Lon.)", value=default_pickup_lon, format="%.4f")
            dropoff_longitude = st.number_input("Dropoff Longitude (Lon.)", value=default_dropoff_lon, format="%.4f")
        with col4:
            pickup_latitude = st.number_input("Pickup Latitude (Lat.)", value=default_pickup_lat, format="%.4f")
            dropoff_latitude = st.number_input("Dropoff Latitude (Lat.)", value=default_dropoff_lat, format="%.4f")

        # عدد الركاب
        st.subheader("🧍 Passenger Count")
        passenger_count = st.slider("Number of Passengers", min_value=1, max_value=8, value=1, step=1)

        # زر التنبؤ داخل الحاوية لتحسين التنظيم
        button_pressed = st.button("💰 Estimate Fare Now", type="primary", use_container_width=True)


with col_map:
    # الخريطة في العمود الأكبر لتكون مرئية وواضحة
    st.subheader("🗺️ Live Path Preview")

    map_data = pd.DataFrame({
        'lat': [pickup_latitude, dropoff_latitude],
        'lon': [pickup_longitude, dropoff_longitude]
    })

    # تحديد مركز الخريطة بشكل ديناميكي
    center_lat = (pickup_latitude + dropoff_latitude) / 2
    center_lon = (pickup_longitude + dropoff_longitude) / 2

    st.map(map_data, zoom=11)


st.divider()

# -----------------------------------
# 💻 منطق استدعاء API (تم الحفاظ عليه كما طلب)
# -----------------------------------

url = 'https://taxifare.lewagon.ai/predict'

if url == 'https://taxifare.lewagon.ai/predict':
    st.info('💡 **Note:** This app uses the official Le Wagon predictive API.')


if button_pressed:

    # 1. بناء القاموس للمعاملات (Parameters) - استخدام المتغيرات كما هي
    params = {
        'pickup_datetime': pickup_datetime,
        'pickup_longitude': pickup_longitude,
        'pickup_latitude': pickup_latitude,
        'dropoff_longitude': dropoff_longitude,
        'dropoff_latitude': dropoff_latitude,
        'passenger_count': passenger_count
    }

    # 2. استدعاء API باستخدام requests
    try:
        with st.spinner('Calculating the magic... please wait.'):
            response = requests.get(url, params=params)

        if response.status_code == 200:
            # 3. استرجاع النتيجة
            prediction = response.json()
            fare = prediction.get('fare', 'N/A')

            st.divider()

            # تجميل عرض النتيجة
            if fare != 'N/A':
                st.snow() # تم تغيير البالونات إلى تأثير الثلج
                st.success(f"## 🎉 The Estimated Fare is: **${fare:.2f}**")
                st.markdown("##### *Prediction is based on the current machine learning model.*")
            else:
                st.error("Prediction failed. Could not retrieve 'fare' from API response.")
                st.json(prediction)
        else:
            # عرض خطأ الخادم بشكل واضح
            st.error(f"❌ Error calling API. Status code: {response.status_code}.")
            st.code(response.text, language='json')

    except requests.exceptions.RequestException as e:
        st.error(f"🔌 Connection Error: {e}. Please check your network.")
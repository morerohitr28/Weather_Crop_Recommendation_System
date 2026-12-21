
import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from modules.soil import (
    analyze_uploaded_soil,
    get_available_soil_types,
    get_soil_information,
    get_soil_parameters
)

from modules.weather import (
    search_locations,
    get_weather_data
)

from modules.crop_prediction import predict_crops


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent
LOGO_PATH = ROOT / "assets" / "logo.png"

st.set_page_config(
    page_title="AgriSmart",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="auto"
)


# ==========================================
# CUSTOM CSS - DESKTOP AND MOBILE
# ==========================================

st.html("""
<style>

.stApp {
    background-color: #F4F9F3 !important;
    color: #183B25;
}

h1, h2, h3 {
    color: #14532D !important;
}

[data-testid="stHeader"] {
    background-color: #F4F9F3 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #E4F2E4 !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p {
    color: #183B25 !important;
}

/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"]
[data-testid="stRadio"] label {
    width: 100%;
    padding: 15px 12px;
    border-radius: 12px;
    margin-bottom: 6px;
    background: transparent;
    cursor: pointer;
    transition: background-color 0.2s ease;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label > div:first-child {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
    overflow: hidden;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label p {
    color: #183B25 !important;
    font-size: 16px;
    font-weight: 600;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label:hover {
    background-color: #D0EDD6 !important;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label:has(input:checked) {
    background-color: #C5E7CB !important;
    border-left: 4px solid #15803C;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label:focus-within {
    outline: 2px solid #15803C;
}

/* VISIBLE INPUT LABELS */

[data-testid="stWidgetLabel"] p,
[data-testid="stRadio"] label p,
[data-testid="stCheckbox"] label p {
    color: #183B25 !important;
    font-weight: 500;
}

/* INPUT FIELDS */

[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #183B25 !important;
    border-color: #C5E7CB !important;
}

input, textarea {
    color: #183B25 !important;
}

input::placeholder,
textarea::placeholder {
    color: #64748B !important;
}

/* NUMBER INPUT BUTTONS */

[data-testid="stNumberInput"] button {
    color: #183B25 !important;
    background-color: #E4F2E4 !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploaderDropzone"] {
    background-color: #E4F2E4 !important;
    border: 1px dashed #15803C !important;
}

[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] span {
    color: #475569 !important;
}

[data-testid="stFileUploaderDropzone"] button span {
    color: #FFFFFF !important;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D5E8D5;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p,
[data-testid="stMetricValue"] {
    color: #14532D !important;
}

/* BUTTONS */

.stButton button,
.stDownloadButton button,
[data-testid="stFileUploaderDropzone"] button {
    background-color: #15803C !important;
    color: #FFFFFF !important;
    border: 1px solid #15803C !important;
    border-radius: 10px !important;
    min-height: 45px;
    padding: 10px 20px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.25s ease;
}

.stButton button:hover:not(:disabled),
.stDownloadButton button:hover:not(:disabled),
[data-testid="stFileUploaderDropzone"] button:hover:not(:disabled) {
    background-color: #14532D !important;
    color: #FFFFFF !important;
    border-color: #14532D !important;
}

.stButton button:focus:not(:hover):not(:disabled),
.stDownloadButton button:focus:not(:hover):not(:disabled) {
    background-color: #15803C !important;
    color: #FFFFFF !important;
    border-color: #15803C !important;
}

.stButton button:focus-visible,
.stDownloadButton button:focus-visible {
    outline: 2px solid #22A447;
    outline-offset: 3px;
}

.stButton button:disabled,
.stDownloadButton button:disabled,
[data-testid="stFileUploaderDropzone"] button:disabled {
    background-color: #CBD5D1 !important;
    color: #64748B !important;
    border-color: #CBD5D1 !important;
    cursor: not-allowed;
}

/* DASHBOARD HERO */

.hero {
    background: linear-gradient(
        135deg,
        #14532D,
        #22A447
    );
    padding: 35px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 38px;
    font-weight: 700;
}

.hero p {
    color: #E4F2E4 !important;
    font-size: 17px;
}

/* CROP PREDICTION */

.prediction-heading {
    text-align: center;
    padding: 15px;
}

.prediction-heading h2 {
    color: #14532D;
    font-size: 30px;
}

.prediction-heading p {
    color: #64748B;
    font-size: 16px;
}

/* PAGE NAVIGATION */

.navigation-title {
    text-align: center;
    color: #14532D;
    font-weight: 600;
    margin-bottom: 15px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #64748B;
    padding: 25px;
    margin-top: 25px;
}

/* ======================================
   MOBILE RESPONSIVE DESIGN
   ====================================== */

@media screen and (max-width: 768px) {

    .block-container {
        padding-top: 3.5rem !important;
        padding-bottom: 1rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    h1 {
        font-size: 28px !important;
    }

    h2 {
        font-size: 23px !important;
    }

    h3 {
        font-size: 19px !important;
    }

    .hero {
        padding: 20px !important;
        margin-bottom: 15px !important;
    }

    .hero h1 {
        font-size: 26px !important;
    }

    .hero p {
        font-size: 14px !important;
    }

    [data-testid="stMetric"] {
        padding: 12px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 24px !important;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.8rem !important;
    }

    .stButton button,
    .stDownloadButton button {
        width: 100% !important;
        min-height: 44px !important;
    }

    input, textarea {
        font-size: 16px !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        padding: 12px !important;
    }

    .prediction-heading {
        padding: 5px !important;
    }

    .prediction-heading h2 {
        font-size: 24px !important;
    }

    .footer {
        padding: 15px !important;
        margin-top: 10px !important;
    }

}

</style>
""")


# ==========================================
# APPLICATION PAGES
# ==========================================

PAGES = [
    "Dashboard",
    "Farmer Details",
    "Soil Analysis",
    "Weather Analysis",
    "Crop Recommendation"
]

NAV_ICONS = {
    "Dashboard": "🏠",
    "Farmer Details": "👤",
    "Soil Analysis": "🧪",
    "Weather Analysis": "☁️",
    "Crop Recommendation": "🌱"
}


# ==========================================
# FEATURED CROPS
# ==========================================

CROP_NAMES = {
    "wheat": "गहू",
    "jowar": "ज्वारी",
    "bajra": "बाजरी",
    "sugarcane": "ऊस",
    "soybean": "सोयाबीन",
    "onion": "कांदा",
    "tomato": "टोमॅटो",
    "potato": "बटाटा",
    "rice": "भात",
    "chickpea": "हरभरा",
    "groundnut": "भुईमूग"
}

CROP_ICONS = {
    "wheat": "🌾",
    "jowar": "🌾",
    "bajra": "🌾",
    "sugarcane": "🎋",
    "soybean": "🫘",
    "onion": "🧅",
    "tomato": "🍅",
    "potato": "🥔",
    "rice": "🍚",
    "chickpea": "🫘",
    "groundnut": "🥜"
}


# ==========================================
# SESSION STATE
# ==========================================

S = st.session_state

defaults = {
    "navigation": "Dashboard",
    "previous_page": None,
    "scroll_version": 0,
    "farmer": None,
    "locations": [],
    "farm_location": None,
    "soil_result": None,
    "confirmed_soil": None,
    "soil_data": None,
    "weather_data": None,
    "crop_results": None,
    "last_image": None,
    "image_bytes": None,
    "image_name": None,
    "soil_mode": "Automatic",
    "weather_mode": "Automatic",
    "manual_soil": {},
    "manual_weather": {},
    "upload_version": 0,
    "weather_message": None
}

for key, value in defaults.items():
    if key not in S:
        S[key] = value


# ==========================================
# AUTOMATIC SCROLL TO TOP
# MOBILE + DESKTOP + ALL PAGES
# ==========================================

def scroll_to_top():

    S.scroll_version += 1

    script = """
    <script>

    function resetScroll() {

        try {

            const win = window.parent;
            const doc = win.document;

            const selectors = [
                '[data-testid="stMain"]',
                '[data-testid="stMainBlockContainer"]',
                '[data-testid="stAppViewContainer"]',
                'section.main',
                'html',
                'body'
            ];

            selectors.forEach(selector => {

                doc.querySelectorAll(selector)
                    .forEach(element => {

                        element.scrollTop = 0;
                        element.scrollLeft = 0;

                    });

            });

            if (doc.scrollingElement) {
                doc.scrollingElement.scrollTop = 0;
            }

            win.scrollTo(0, 0);

        } catch (error) {

            console.warn(
                "Scroll reset unavailable:",
                error
            );

        }

    }

    resetScroll();

    requestAnimationFrame(resetScroll);

    [100, 300, 500, 800].forEach(delay => {

        setTimeout(resetScroll, delay);

    });

    </script>
    """

    components.html(
        script
        + f"<!-- Navigation {S.scroll_version} -->",
        height=0,
        width=0
    )


# ==========================================
# WEATHER CACHE
# ==========================================

@st.cache_data(ttl=600, show_spinner=False)
def fetch_weather(latitude, longitude):

    return get_weather_data(
        latitude,
        longitude
    )


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def navigate(page):

    S.navigation = page


def save_data(key, data):

    if S[key] != data:

        S[key] = data
        S.crop_results = None


def reset_soil():

    S.soil_result = None
    S.confirmed_soil = None
    S.soil_data = None
    S.crop_results = None


def reset_weather():

    S.weather_data = None
    S.crop_results = None
    S.weather_message = None


def reset_image():

    S.last_image = None
    S.image_bytes = None
    S.image_name = None
    S.upload_version += 1


def location_label(location):

    if not location:
        return "Not specified"

    parts = []

    for key in [
        "name",
        "admin2",
        "admin1",
        "country"
    ]:

        value = location.get(key)

        if value and str(value) not in parts:
            parts.append(str(value))

    return ", ".join(parts)


def soil_metrics(data):

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Nitrogen (N)",
        f"{data['N']:.2f}"
    )

    c2.metric(
        "Phosphorus (P)",
        f"{data['P']:.2f}"
    )

    c3.metric(
        "Potassium (K)",
        f"{data['K']:.2f}"
    )

    c4.metric(
        "Soil pH",
        f"{data['ph']:.2f}"
    )


def weather_metrics(data):

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Temperature",
        f"{data['temperature']:.2f} °C"
    )

    c2.metric(
        "Humidity",
        f"{data['humidity']:.2f}%"
    )

    c3.metric(
        "Rainfall",
        f"{data['rainfall']:.2f} mm"
    )


def mode_selector(kind):

    key = kind + "_mode"
    widget = key + "_widget"

    def changed():

        S[key] = S[widget]

        save_data(
            kind + "_data",
            None
        )

        if kind == "weather":
            S.weather_message = None

    return st.radio(
        kind.title() + " Analysis Mode",
        ["Automatic", "Manual"],
        index=["Automatic", "Manual"].index(
            S[key]
        ),
        horizontal=True,
        key=widget,
        on_change=changed
    )


def validate_weather(data):

    if not isinstance(data, dict):

        raise ValueError(
            "Invalid weather response."
        )

    required = [
        "temperature",
        "humidity",
        "rainfall"
    ]

    if any(
        data.get(key) is None
        for key in required
    ):

        raise ValueError(
            "Incomplete weather data."
        )

    return data


# ==========================================
# BACK AND NEXT BUTTONS
# ==========================================

def page_navigation(page):

    index = PAGES.index(page)

    st.divider()

    st.html(
        f'<div class="navigation-title">'
        f'Page {index + 1} of {len(PAGES)}'
        f'</div>'
    )

    left, back_col, next_col, right = st.columns(
        [1, 2, 2, 1]
    )

    required = {
        "Farmer Details": "farmer",
        "Soil Analysis": "soil_data",
        "Weather Analysis": "weather_data"
    }.get(page)

    next_disabled = bool(
        required and not S[required]
    )

    back_col.button(
        "⬅️ Back",
        key=f"back_{index}",
        use_container_width=True,
        disabled=(index == 0),
        on_click=navigate,
        args=(PAGES[max(0, index - 1)],)
    )

    next_col.button(
        "Finish ✓"
        if index == len(PAGES) - 1
        else "Next ➡️",
        key=f"next_{index}",
        use_container_width=True,
        disabled=next_disabled,
        on_click=navigate,
        args=(PAGES[(index + 1) % len(PAGES)],)
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    if LOGO_PATH.exists():

        st.image(
            str(LOGO_PATH),
            width=130
        )

    st.title("🌱 AgriSmart")

    st.caption(
        "AI-Powered Agricultural System"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        PAGES,
        key="navigation",
        format_func=lambda name: (
            f"{NAV_ICONS[name]}   {name}"
        ),
        label_visibility="collapsed"
    )

    st.divider()

    st.subheader("System Status")

    status = st.container()


# ==========================================
# SCROLL TO TOP BEFORE RENDERING ANY PAGE
# ==========================================

if S.previous_page != page:

    S.previous_page = page

    scroll_to_top()


# ==========================================
# PAGE 1: DASHBOARD
# ==========================================

if page == "Dashboard":

    st.html(
        '<div class="hero">'
        '<h1>🌱 Welcome to AgriSmart</h1>'
        '<p>Intelligent Weather and Soil-Based '
        'Crop Recommendation System</p>'
        '</div>'
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Soil Categories", "6")

    c2.metric(
        "Featured Crops",
        len(CROP_NAMES)
    )

    c3.metric("ML Models", "3")

    c4.metric("Input Parameters", "7")

    st.divider()

    # SYSTEM FEATURES

    st.subheader("System Features")

    c1, c2 = st.columns(2)

    with c1:

        st.success(
            "🧪 AI Soil Image Classification"
        )

        st.success(
            "🌱 Automatic Soil Parameters"
        )

        st.success(
            "✍️ Manual Soil Parameters"
        )

        st.success(
            "📍 Farm Location Identification"
        )

    with c2:

        st.success(
            "🌦️ Automatic Weather Analysis"
        )

        st.success(
            "✍️ Manual Weather Analysis"
        )

        st.success(
            "🌧️ Historical Rainfall Analysis"
        )

        st.success(
            "🌾 Random Forest Crop Prediction"
        )

    st.divider()

    # FEATURED CROPS - OLD DESIGN

    st.subheader("🌾 Featured Crops")

    columns = st.columns(4)

    for index, (crop, marathi) in enumerate(
        CROP_NAMES.items()
    ):

        with columns[index % 4]:

            st.success(
                f"{crop.title()} ({marathi})"
            )

    st.divider()

    # SYSTEM WORKFLOW

    st.subheader("System Workflow")

    steps = [
        "Enter Farmer Details",
        "Complete Soil Analysis",
        "Complete Weather Analysis",
        "Get Top 3 Crop Recommendations",
        "Download Analysis Report"
    ]

    for index, step in enumerate(
        steps,
        start=1
    ):

        st.info(
            f"Step {index}: {step}"
        )


# ==========================================
# PAGE 2: FARMER DETAILS
# ==========================================

elif page == "Farmer Details":

    st.title("👨‍🌾 Farmer Details")

    st.caption(
        "Enter farmer and agricultural land information"
    )

    old = S.farmer or {}

    with st.container(border=True):

        c1, c2 = st.columns(2)

        with c1:

            name = st.text_input(
                "Farmer Name",
                value=old.get("name", ""),
                placeholder="Enter farmer name",
                key="farmer_name_input"
            )

            village = st.text_input(
                "Village / City",
                value=old.get("location", ""),
                placeholder="Enter village or city",
                key="farmer_location_input"
            )

        with c2:

            district = st.text_input(
                "District",
                value=old.get("district", ""),
                placeholder="Enter district",
                key="farmer_district_input"
            )

            area = st.number_input(
                "Land Area (Acres)",
                min_value=0.1,
                value=float(
                    old.get("land_area", 1.0)
                ),
                step=0.1,
                key="farmer_area_input"
            )

    # SAVE FARMER DETAILS

    if st.button(
        "Save Farmer Details",
        key="save_farmer_details"
    ):

        if not name.strip() or not village.strip():

            st.error(
                "Enter farmer name and location."
            )

        else:

            new_farmer = {
                "name": name.strip(),
                "location": village.strip(),
                "district": district.strip(),
                "land_area": area
            }

            if S.farmer != new_farmer:

                S.farmer = new_farmer
                S.locations = []
                S.farm_location = None

                reset_soil()
                reset_weather()
                reset_image()

                S.manual_soil = {}
                S.manual_weather = {}

            st.success(
                "Farmer details saved successfully!"
            )

            if not S.locations:

                try:

                    with st.spinner(
                        "Searching farm location..."
                    ):

                        S.locations = search_locations(
                            village.strip()
                        )

                    if not S.locations:

                        st.warning(
                            "No matching location found. "
                            "Manual weather mode is available."
                        )

                except Exception as e:

                    st.warning(
                        f"Location search failed: {e}"
                    )

    # CONFIRM FARM LOCATION

    if S.locations:

        st.subheader(
            "📍 Confirm Farm Location"
        )

        selected_index = st.selectbox(
            "Select Correct Location",
            options=range(len(S.locations)),
            format_func=lambda i: location_label(
                S.locations[i]
            )
        )

        if st.button(
            "Confirm Location",
            key="confirm_farm_location"
        ):

            selected_location = S.locations[
                selected_index
            ]

            if S.farm_location != selected_location:

                reset_weather()

                S.manual_weather = {}

            S.farm_location = selected_location

            st.success(
                "Farm location confirmed!"
            )

    # SAVED FARMER INFORMATION

    if S.farmer:

        st.divider()

        st.subheader(
            "Saved Farmer Information"
        )

        c1, c2 = st.columns(2)

        with c1:

            st.write(
                f"**Farmer Name:** "
                f"{S.farmer['name']}"
            )

            st.write(
                f"**Village / City:** "
                f"{S.farmer['location']}"
            )

        with c2:

            st.write(
                f"**District:** "
                f"{S.farmer['district']}"
            )

            st.write(
                f"**Land Area:** "
                f"{S.farmer['land_area']} acres"
            )

    if S.farm_location:

        st.success(
            "Confirmed Location: "
            + location_label(S.farm_location)
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Latitude",
            round(
                S.farm_location["latitude"],
                4
            )
        )

        c2.metric(
            "Longitude",
            round(
                S.farm_location["longitude"],
                4
            )
        )


# ==========================================
# PAGE 3: SOIL ANALYSIS
# ==========================================

elif page == "Soil Analysis":

    st.title("🧪 Soil Analysis")

    st.caption(
        "Soil image classification and parameter analysis"
    )

    mode = mode_selector("soil")

    st.divider()

    soil_types = list(
        get_available_soil_types()
    )

    # AUTOMATIC SOIL ANALYSIS

    if mode == "Automatic":

        st.subheader(
            "📷 Upload Soil Image"
        )

        uploaded = st.file_uploader(
            "Select Soil Image",
            type=[
                "jpg",
                "jpeg",
                "png",
                "webp"
            ],
            key=f"upload_{S.upload_version}"
        )

        if uploaded is not None:

            image_bytes = uploaded.getvalue()

            image_hash = hashlib.sha256(
                image_bytes
            ).hexdigest()

            if image_hash != S.last_image:

                reset_soil()

                S.last_image = image_hash

            S.image_bytes = image_bytes
            S.image_name = uploaded.name

        # DISPLAY UPLOADED IMAGE

        if S.image_bytes is not None:

            c1, c2 = st.columns(2)

            with c1:

                st.image(
                    S.image_bytes,
                    caption="Uploaded Soil Image",
                    use_container_width=True
                )

            with c2:

                st.subheader(
                    "Image Information"
                )

                st.write(
                    f"**File Name:** "
                    f"{S.image_name}"
                )

                st.write(
                    f"**File Size:** "
                    f"{len(S.image_bytes)/1024:.2f} KB"
                )

                st.write(
                    "**Algorithm:** HOG + HSV + SVM"
                )

                if st.button(
                    "Analyze Soil Image",
                    key="analyze_soil_image"
                ):

                    reset_soil()

                    try:

                        with st.spinner(
                            "Analyzing soil image..."
                        ):

                            S.soil_result = (
                                analyze_uploaded_soil(
                                    S.image_name,
                                    S.image_bytes
                                )
                            )

                    except Exception as e:

                        st.error(
                            f"Soil analysis failed: {e}"
                        )

        # SOIL CLASSIFICATION RESULT

        result = S.soil_result

        if result:

            st.divider()

            if (
                result.get("success")
                and result.get("valid", True)
                and result.get("predicted_soil_type")
            ):

                st.success(
                    "Valid soil image detected by the model!"
                )

                predicted = str(
                    result["predicted_soil_type"]
                ).lower()

                confidence = float(
                    result.get("confidence", 0)
                )

                confidence = max(
                    0.0,
                    min(1.0, confidence)
                )

                c1, c2 = st.columns(2)

                c1.metric(
                    "Predicted Soil Type",
                    predicted.title()
                )

                c2.metric(
                    "Model Confidence",
                    f"{confidence * 100:.2f}%"
                )

                st.progress(confidence)

                st.caption(
                    "Model confidence is not verified "
                    "classification accuracy."
                )

                default = (
                    S.confirmed_soil
                    or predicted
                )

                selected = st.selectbox(
                    "Confirm Soil Type",
                    soil_types,
                    index=(
                        soil_types.index(default)
                        if default in soil_types
                        else 0
                    ),
                    format_func=str.title,
                    key="confirm_" + str(S.last_image)
                )

                if st.button(
                    "Confirm Soil Type",
                    key="confirm_soil_type"
                ):

                    try:

                        data = get_soil_parameters(
                            selected
                        )

                        S.confirmed_soil = selected

                        save_data(
                            "soil_data",
                            data
                        )

                    except Exception as e:

                        st.error(str(e))

            else:

                st.error(
                    result.get(
                        "message",
                        "Incorrect image! "
                        "Please upload a soil image only."
                    )
                )

        # AUTOMATIC SOIL PARAMETERS

        if S.confirmed_soil:

            try:

                data = get_soil_parameters(
                    S.confirmed_soil
                )

                save_data(
                    "soil_data",
                    data
                )

                st.divider()

                st.success(
                    "Confirmed Soil: "
                    + S.confirmed_soil.title()
                )

                information = get_soil_information(
                    S.confirmed_soil
                )

                st.info(
                    information["description"]
                )

                st.subheader(
                    "Automatic Soil Parameters"
                )

                soil_metrics(
                    S.soil_data
                )

                st.caption(
                    "NPK and pH are reference estimates, "
                    "not laboratory measurements."
                )

                st.success(
                    "Automatic soil analysis completed!"
                )

            except Exception as e:

                save_data(
                    "soil_data",
                    None
                )

                st.error(str(e))

        # CLEAR SOIL ANALYSIS

        if st.button(
            "Clear Soil Analysis",
            key="clear_soil_analysis"
        ):

            reset_soil()
            reset_image()

            st.rerun()

    # MANUAL SOIL ANALYSIS

    else:

        st.subheader(
            "✍️ Manual Soil Parameters"
        )

        st.info(
            "Enter soil test values using "
            "the model's training units."
        )

        old = S.manual_soil

        default_type = old.get(
            "soil_type",
            S.confirmed_soil or soil_types[0]
        )

        with st.container(border=True):

            selected = st.selectbox(
                "Select Soil Type",
                soil_types,
                index=(
                    soil_types.index(default_type)
                    if default_type in soil_types
                    else 0
                ),
                format_func=str.title,
                key="manual_soil_type_input"
            )

            c1, c2, c3, c4 = st.columns(4)

            nitrogen = c1.number_input(
                "Nitrogen (N)",
                min_value=0.0,
                value=old.get("N"),
                step=1.0,
                key="manual_n_input"
            )

            phosphorus = c2.number_input(
                "Phosphorus (P)",
                min_value=0.0,
                value=old.get("P"),
                step=1.0,
                key="manual_p_input"
            )

            potassium = c3.number_input(
                "Potassium (K)",
                min_value=0.0,
                value=old.get("K"),
                step=1.0,
                key="manual_k_input"
            )

            ph = c4.number_input(
                "Soil pH",
                min_value=0.0,
                max_value=14.0,
                value=old.get("ph"),
                step=0.1,
                key="manual_ph_input"
            )

        current_soil = {
            "soil_type": selected,
            "N": nitrogen,
            "P": phosphorus,
            "K": potassium,
            "ph": ph,
            "source": "Manual Input"
        }

        if (
            S.soil_data is not None
            and S.soil_data != current_soil
        ):

            save_data(
                "soil_data",
                None
            )

        if st.button(
            "Save Soil Parameters",
            key="save_soil_parameters"
        ):

            if any(
                value is None
                for value in [
                    nitrogen,
                    phosphorus,
                    potassium,
                    ph
                ]
            ):

                save_data(
                    "soil_data",
                    None
                )

                st.error(
                    "Enter all four soil parameters."
                )

            else:

                S.manual_soil = (
                    current_soil.copy()
                )

                save_data(
                    "soil_data",
                    current_soil.copy()
                )

                st.success(
                    "Manual soil parameters saved!"
                )

        if S.soil_data:

            st.divider()

            st.subheader(
                "Saved Soil Parameters"
            )

            soil_metrics(
                S.soil_data
            )


# ==========================================
# PAGE 4: WEATHER ANALYSIS
# ==========================================

elif page == "Weather Analysis":

    st.title("🌦️ Weather Analysis")

    st.caption(
        "Current weather, historical rainfall "
        "and rainfall forecast"
    )

    mode = mode_selector("weather")

    st.divider()

    # AUTOMATIC WEATHER ANALYSIS

    if mode == "Automatic":

        location = S.farm_location

        if not location:

            st.warning(
                "Confirm your farm location "
                "or select Manual mode."
            )

        else:

            st.info(
                "Farm Location: "
                + location_label(location)
            )

            # ANALYZE WEATHER BUTTON

            if st.button(
                "🌦️ Analyze Weather",
                key="analyze_weather"
            ):

                S.weather_message = None

                try:

                    with st.spinner(
                        "Fetching weather data..."
                    ):

                        data = fetch_weather(
                            location["latitude"],
                            location["longitude"]
                        )

                        data = validate_weather(
                            data
                        )

                        save_data(
                            "weather_data",
                            data
                        )

                    S.weather_message = (
                        "Weather analysis completed!"
                    )

                except Exception as e:

                    st.error(
                        f"Weather analysis failed: {e}"
                    )

                    st.info(
                        "Manual weather mode is available."
                    )

            data = S.weather_data

            if data:

                if S.weather_message:

                    st.success(
                        S.weather_message
                    )

                # CURRENT WEATHER

                st.subheader(
                    "Current Weather"
                )

                weather_items = [
                    (
                        "temperature",
                        "Temperature",
                        " °C"
                    ),
                    (
                        "humidity",
                        "Humidity",
                        "%"
                    ),
                    (
                        "wind_speed",
                        "Wind Speed",
                        " km/h"
                    ),
                    (
                        "current_rainfall",
                        "Current Rainfall",
                        " mm"
                    )
                ]

                for col, item in zip(
                    st.columns(4),
                    weather_items
                ):

                    key, label, unit = item

                    value = data.get(key)

                    col.metric(
                        label,
                        f"{value:.2f}{unit}"
                        if value is not None
                        else "Unavailable"
                    )

                st.info(
                    "Weather Condition: "
                    + str(
                        data.get(
                            "weather_condition",
                            "Unknown"
                        )
                    )
                )

                st.caption(
                    "Current rainfall refers to "
                    "the API reporting interval."
                )

                st.divider()

                # RAINFALL ANALYSIS

                st.subheader(
                    "🌧️ Rainfall Analysis"
                )

                periods = [
                    (
                        "rainfall_7_days",
                        "Last 7 Days"
                    ),
                    (
                        "rainfall_30_days",
                        "Last 30 Days"
                    ),
                    (
                        "rainfall_90_days",
                        "Last 90 Days"
                    ),
                    (
                        "forecast_rainfall",
                        "Next 7 Days"
                    )
                ]

                chart = {}

                for col, item in zip(
                    st.columns(4),
                    periods
                ):

                    key, label = item

                    value = data.get(key)

                    col.metric(
                        label,
                        f"{value:.2f} mm"
                        if value is not None
                        else "Unavailable"
                    )

                    if value is not None:

                        chart[label] = value

                if chart:

                    rainfall_df = pd.DataFrame({
                        "Rainfall (mm)": chart
                    })

                    st.bar_chart(
                        rainfall_df,
                        color="#15803C"
                    )

                st.caption(
                    "Historical periods overlap. "
                    "Next 7 days is forecast data."
                )

                st.divider()

                # RAINFALL RISK ANALYSIS

                st.subheader(
                    "Rainfall Risk Analysis"
                )

                risk = str(
                    data.get(
                        "rainfall_risk",
                        "Unavailable"
                    )
                )

                if risk.lower() == "very high":

                    st.error(
                        f"Forecast Rainfall Level: {risk}"
                    )

                elif risk.lower() in [
                    "high",
                    "moderate"
                ]:

                    st.warning(
                        f"Forecast Rainfall Level: {risk}"
                    )

                else:

                    st.info(
                        f"Forecast Rainfall Level: {risk}"
                    )

                st.caption(
                    "Illustrative thresholds, "
                    "not official weather warnings."
                )

                st.caption(
                    "Source: Open-Meteo | Updated: "
                    + str(
                        data.get(
                            "updated_at",
                            "Unknown"
                        )
                    )
                )

                if data["rainfall"] == 0:

                    st.info(
                        "No precipitation was reported "
                        "for the selected rainfall period."
                    )

                st.success(
                    "Automatic weather parameters saved!"
                )

                # REFRESH WEATHER BUTTON

                if st.button(
                    "🔄 Refresh Weather Data",
                    key="refresh_weather"
                ):

                    try:

                        fetch_weather.clear()

                        with st.spinner(
                            "Refreshing weather data..."
                        ):

                            updated_data = fetch_weather(
                                location["latitude"],
                                location["longitude"]
                            )

                            updated_data = validate_weather(
                                updated_data
                            )

                            save_data(
                                "weather_data",
                                updated_data
                            )

                        S.weather_message = (
                            "Weather data refreshed successfully!"
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            f"Weather refresh failed: {e}"
                        )

                        st.info(
                            "Previous weather data retained."
                        )

    # MANUAL WEATHER ANALYSIS

    else:

        st.subheader(
            "✍️ Manual Weather Parameters"
        )

        old = S.manual_weather

        with st.container(border=True):

            c1, c2, c3 = st.columns(3)

            temperature = c1.number_input(
                "Temperature (°C)",
                value=old.get("temperature"),
                step=0.1,
                key="manual_temperature_input"
            )

            humidity = c2.number_input(
                "Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                value=old.get("humidity"),
                step=0.1,
                key="manual_humidity_input"
            )

            rainfall = c3.number_input(
                "Rainfall (mm)",
                min_value=0.0,
                value=old.get("rainfall"),
                step=0.1,
                key="manual_rainfall_input"
            )

            periods = [
                "Previous 30 days",
                "Previous 90 days",
                "Seasonal rainfall",
                "Annual rainfall"
            ]

            old_period = old.get(
                "rainfall_period",
                periods[0]
            )

            rainfall_period = st.selectbox(
                "Rainfall Measurement Period",
                periods,
                index=(
                    periods.index(old_period)
                    if old_period in periods
                    else 0
                ),
                key="manual_rainfall_period_input"
            )

        current_weather = {
            "temperature": temperature,
            "humidity": humidity,
            "rainfall": rainfall,
            "rainfall_period": rainfall_period,
            "source": "Manual Input"
        }

        if (
            S.weather_data is not None
            and S.weather_data != current_weather
        ):

            save_data(
                "weather_data",
                None
            )

        if st.button(
            "Save Weather Parameters",
            key="save_weather_parameters"
        ):

            if any(
                value is None
                for value in [
                    temperature,
                    humidity,
                    rainfall
                ]
            ):

                save_data(
                    "weather_data",
                    None
                )

                st.error(
                    "Enter all three weather parameters."
                )

            else:

                S.manual_weather = (
                    current_weather.copy()
                )

                save_data(
                    "weather_data",
                    current_weather.copy()
                )

                st.success(
                    "Manual weather parameters saved!"
                )

        if S.weather_data:

            st.divider()

            st.subheader(
                "Saved Weather Parameters"
            )

            weather_metrics(
                S.weather_data
            )


# ==========================================
# PAGE 5: CROP RECOMMENDATION
# ==========================================

elif page == "Crop Recommendation":

    st.title("🌾 Crop Recommendation")

    st.caption(
        "AI-Based Crop Suitability Analysis"
    )

    soil = S.soil_data

    weather = S.weather_data

    farmer = S.farmer or {}

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Soil Analysis",
        "Completed" if soil else "Pending"
    )

    c2.metric(
        "Weather Analysis",
        "Completed" if weather else "Pending"
    )

    ready_count = (
        (4 if soil else 0)
        + (3 if weather else 0)
    )

    c3.metric(
        "Input Parameters",
        f"{ready_count}/7"
    )

    st.divider()

    # CHECK ANALYSIS STATUS

    if not soil or not weather:

        if not soil:

            st.warning(
                "Complete Soil Analysis first."
            )

        if not weather:

            st.warning(
                "Complete Weather Analysis first."
            )

        st.info(
            "Use Back or the sidebar "
            "to complete the analysis."
        )

    else:

        # FARM INFORMATION

        st.subheader(
            "👨‍🌾 Farm Information"
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            st.markdown(
                "**Farmer Name:**"
            )

            st.write(
                farmer.get(
                    "name",
                    "Not provided"
                )
            )

        with c2:

            st.markdown(
                "**Location:**"
            )

            st.write(
                location_label(S.farm_location)
                if S.farm_location
                else farmer.get(
                    "location",
                    "Not provided"
                )
            )

        with c3:

            st.markdown(
                "**Soil Type:**"
            )

            st.write(
                soil["soil_type"].title()
            )

        st.divider()

        # SEVEN INPUT PARAMETERS

        st.subheader(
            "🤖 Final Model Input Parameters"
        )

        soil_metrics(soil)

        weather_metrics(weather)

        c1, c2 = st.columns(2)

        c1.success(
            "Soil Mode: "
            + S.soil_mode
        )

        c2.success(
            "Weather Mode: "
            + S.weather_mode
        )

        st.caption(
            "Rainfall Period: "
            + weather.get(
                "rainfall_period",
                "Not specified"
            )
        )

        st.success(
            "All seven model parameters are ready!"
        )

        st.caption(
            "Educational prediction: Training data, "
            "soil units and rainfall periods "
            "require validation."
        )

        st.divider()

        # CROP PREDICTION

        st.html(
            '<div class="prediction-heading">'
            '<h2>🌾 Crop Prediction</h2>'
            '<p>Algorithm: Random Forest Classifier</p>'
            '</div>'
        )

        if st.button(
            "🌱 Get Crop Recommendations",
            key="get_crop_recommendations",
            use_container_width=True
        ):

            S.crop_results = None

            try:

                with st.spinner(
                    "Analyzing crop suitability..."
                ):

                    results = predict_crops(
                        soil,
                        weather,
                        top_n=3
                    )

                    if not results:

                        raise ValueError(
                            "No crop predictions returned."
                        )

                    S.crop_results = {
                        "results": results[:3],
                        "soil_data": soil.copy(),
                        "weather_data": weather.copy(),
                        "soil_mode": S.soil_mode,
                        "weather_mode": S.weather_mode
                    }

            except Exception as e:

                st.error(
                    f"Crop prediction failed: {e}"
                )

        # TOP 3 CROP RECOMMENDATIONS

        saved = S.crop_results

        if (
            saved
            and saved["soil_data"] == soil
            and saved["weather_data"] == weather
            and saved.get("soil_mode") == S.soil_mode
            and saved.get("weather_mode") == S.weather_mode
        ):

            results = saved["results"]

            st.success(
                "Crop prediction completed successfully!"
            )

            st.subheader(
                "🏆 Top 3 Recommended Crops"
            )

            medals = [
                "🥇",
                "🥈",
                "🥉"
            ]

            for index, crop in enumerate(
                results
            ):

                crop_name = str(
                    crop["crop"]
                ).strip()

                crop_key = crop_name.lower()

                marathi = CROP_NAMES.get(
                    crop_key,
                    ""
                )

                icon = CROP_ICONS.get(
                    crop_key,
                    "🌱"
                )

                display_name = (
                    f"{crop_name.title()} ({marathi})"
                    if marathi
                    else crop_name.title()
                )

                score = float(
                    crop["confidence"]
                )

                with st.container(border=True):

                    c1, c2 = st.columns(
                        [3, 1]
                    )

                    with c1:

                        st.subheader(
                            f"{medals[index]} "
                            f"{icon} "
                            f"{display_name}"
                        )

                        st.caption(
                            "Highest Ranked Crop"
                            if index == 0
                            else "Alternative Crop"
                        )

                    with c2:

                        st.metric(
                            "Model Score",
                            f"{score:.2f}%"
                        )

                    st.progress(
                        max(
                            0.0,
                            min(
                                1.0,
                                score / 100
                            )
                        )
                    )

            # CROP COMPARISON CHART

            st.subheader(
                "📊 Crop Recommendation Comparison"
            )

            crop_df = pd.DataFrame({

                "Crop": [
                    str(crop["crop"]).title()
                    for crop in results
                ],

                "Model Score (%)": [
                    crop["confidence"]
                    for crop in results
                ]

            })

            st.bar_chart(
                crop_df.set_index("Crop"),
                color="#15803C"
            )

            st.caption(
                "Model scores are not guaranteed "
                "crop success rates. Verify results "
                "before making farming decisions."
            )

            # DOWNLOAD ANALYSIS REPORT

            st.subheader(
                "📥 Download Analysis Report"
            )

            report_rows = []

            for rank, crop in enumerate(
                results,
                start=1
            ):

                report_rows.append({

                    "Farmer": farmer.get(
                        "name",
                        ""
                    ),

                    "Location": (
                        location_label(S.farm_location)
                        if S.farm_location
                        else farmer.get(
                            "location",
                            ""
                        )
                    ),

                    "District": farmer.get(
                        "district",
                        ""
                    ),

                    "Land Area": farmer.get(
                        "land_area",
                        ""
                    ),

                    "Soil Type": soil["soil_type"],

                    "Soil Mode": S.soil_mode,

                    "Weather Mode": S.weather_mode,

                    "Soil Source": soil.get(
                        "source",
                        ""
                    ),

                    "Weather Source": weather.get(
                        "source",
                        ""
                    ),

                    "Nitrogen": soil["N"],

                    "Phosphorus": soil["P"],

                    "Potassium": soil["K"],

                    "pH": soil["ph"],

                    "Temperature": weather["temperature"],

                    "Humidity": weather["humidity"],

                    "Rainfall": weather["rainfall"],

                    "Rainfall Period": weather.get(
                        "rainfall_period",
                        ""
                    ),

                    "Rainfall 7 Days": weather.get(
                        "rainfall_7_days",
                        ""
                    ),

                    "Rainfall 30 Days": weather.get(
                        "rainfall_30_days",
                        ""
                    ),

                    "Rainfall 90 Days": weather.get(
                        "rainfall_90_days",
                        ""
                    ),

                    "Forecast Rainfall": weather.get(
                        "forecast_rainfall",
                        ""
                    ),

                    "Rainfall Risk": weather.get(
                        "rainfall_risk",
                        "Not available"
                    ),

                    "Rank": rank,

                    "Recommended Crop": crop["crop"],

                    "Marathi Name": CROP_NAMES.get(
                        str(crop["crop"]).strip().lower(),
                        ""
                    ),

                    "Model Score": crop["confidence"],

                    "Prediction Mode": "Educational"

                })

            report_df = pd.DataFrame(
                report_rows
            )

            csv_data = report_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Download Crop Analysis Report",
                data=csv_data,
                file_name="AgriSmart_Report.csv",
                mime="text/csv"
            )


# ==========================================
# COMMON PAGE NAVIGATION
# ==========================================

page_navigation(page)


# ==========================================
# SIDEBAR SYSTEM STATUS
# ==========================================

with status:

    status_items = [
        (
            "farmer",
            "Farmer Registration"
        ),
        (
            "farm_location",
            "Location Confirmation"
        ),
        (
            "soil_data",
            "Soil Analysis"
        ),
        (
            "weather_data",
            "Weather Analysis"
        ),
        (
            "crop_results",
            "Crop Prediction"
        )
    ]

    for key, label in status_items:

        if S[key]:

            st.success(
                label + " Completed"
            )

        else:

            st.info(
                label + " Pending"
            )

    if S.soil_data:

        st.caption(
            "Soil Type: "
            + S.soil_data["soil_type"].title()
        )

    st.divider()

    st.subheader(
        "Analysis Modes"
    )

    st.write(
        "**Soil:** "
        + S.soil_mode
    )

    st.write(
        "**Weather:** "
        + S.weather_mode
    )

    st.divider()

    st.subheader(
        "Machine Learning"
    )

    st.info(
        "HOG + HSV + SVM"
    )

    st.info(
        "Random Forest Classifier"
    )


# ==========================================
# COMMON FOOTER
# ==========================================

st.html(
    '<div class="footer">'
    '<hr>'
    '<b>🌱 AgriSmart</b>'
    '<p>Intelligent Weather and Soil-Based '
    'Crop Recommendation System</p>'
    '<p>Artificial Intelligence &amp; Machine Learning</p>'
    '</div>'
)

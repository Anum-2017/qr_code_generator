import streamlit as st
import qrcode
from PIL import Image
import io
import os

# --- Page Setup ---
st.set_page_config(page_title="QR Code Generator", page_icon="📱", layout="centered")

# --- Custom CSS ---
st.markdown("""
    <style>
    .title { text-align: center; font-size: 2.5em; font-weight: bold; color: #4A4A4A; }
    .subtitle { text-align: center; color: #666; font-size: 1.2em; margin-bottom: 20px; }

    /* Main area buttons */
    .stButton > button {
        background-color: #3B82F6;
        color: white;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }

    /* Download button */
    .stDownloadButton > button {
        background-color: #10B981;
        color: white;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }

    /* Sidebar form button styling */
    div[data-testid="stSidebar"] button {
        background-color: #F59E0B !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- Title ---
st.markdown('<h1 class="title">📱 QR Code Generator</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Generate and download QR codes with custom color and media logos</p>', unsafe_allow_html=True)

# --- Sidebar Form ---
with st.sidebar.form("qr_form"):
    st.subheader("🧾 QR Settings")

    data = st.text_input("🔗 Enter text or URL", placeholder="e.g., https://yourwebsite.com")

    # fg_color = st.color_picker("🎨 Pick QR Color", "#000000")
    # bg_color = st.color_picker("🖼️ Pick Background Color", "#ffffff")
    col1, col2 = st.columns(2)

    with col1:
      fg_color = st.color_picker("🎨 Pick QR Color", "#000000")

    with col2:
      bg_color = st.color_picker("🖼️ Pick Bg Color", "#ffffff")

    logos = {
        "None": None,
        "LinkedIn": "linkedin.png",
        "Facebook": "facebook.png",
        "Instagram": "instagram.png",
        "GitHub": "github.png",
        "YouTube": "youtube.png",
        "WhatsApp": "whatsapp.png",
        "Snapchat": "snapchat.png",

    }

    selected_logo = st.selectbox("🌐 Choose a platform logo", list(logos.keys()))
    uploaded_logo = st.file_uploader("📤 Or upload your own logo", type=["png", "jpg", "jpeg"])

    submit = st.form_submit_button("✨ Generate QR Code")

# --- QR Code Logic ---
if submit:
    if not data:
        st.warning("⚠️ Please enter some text or URL.")
    else:
        # Create QR Code
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
        qr.add_data(data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color=fg_color, back_color=bg_color).convert("RGB")

        # Load logo
        logo = None
        if uploaded_logo is not None:
            try:
                logo = Image.open(uploaded_logo)
            except:
                st.error("🚫 Could not load uploaded logo.")
        elif selected_logo != "None":
            logo_path = os.path.join("assets", logos[selected_logo])
            if os.path.exists(logo_path):
                try:
                    logo = Image.open(logo_path)
                except:
                    st.error(f"🚫 Could not load logo from {logo_path}")
            else:
                st.warning(f"⚠️ Logo not found in {logo_path}")

        # Paste logo in center
        if logo:
            try:
                logo_size = qr_img.size[0] // 4
                logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)

                if logo.mode != 'RGBA':
                    logo = logo.convert("RGBA")

                qr_img = qr_img.convert("RGBA")
                pos = (
                    (qr_img.size[0] - logo_size) // 2,
                    (qr_img.size[1] - logo_size) // 2
                )

                qr_img.paste(logo, pos, mask=logo)
            except Exception as e:
                st.error(f"🚫 Error pasting logo: {e}")

        # Show QR code
        st.success("✅ QR Code Generated!")
        st.image(qr_img, caption="Here is your QR Code", use_container_width=True)

        # Download button
        buf = io.BytesIO()
        qr_img.save(buf, format="PNG")
        st.download_button("📥 Download QR Code", buf.getvalue(), file_name="qr_code.png", mime="image/png")

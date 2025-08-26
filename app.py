# app.py
import streamlit as st
import google.generativeai as genai
import os

# ==============================================================================
# KONFIGURASI APLIKASI STREAMLIT
# ==============================================================================

st.set_page_config(
    page_title="Ahli Masak Chatbot",
    page_icon="🍳",
    layout="wide"
)

st.title("👨‍🍳 Ahli Masak Chatbot")
st.caption("Chatbot yang akan memberikan resep masakan yang Anda inginkan.")

# ==============================================================================
# KONFIGURASI API KEY GEMINI (PRAKTIK TERBAIK: DARI STREAMLIT SECRETS)
# ==============================================================================
# Pastikan Anda telah membuat file .streamlit/secrets.toml
# dengan isi: GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
except Exception as e:
    st.error(f"⚠️ Error: API Key tidak ditemukan. Pastikan Anda telah mengatur API Key di Streamlit Secrets.")
    st.info("Silakan ikuti instruksi di bawah untuk menyiapkan API Key.")
    st.stop() # Hentikan eksekusi jika API Key tidak ada

# ==============================================================================
# MANAJEMEN SESI UNTUK RIWAYAT CHAT
# ==============================================================================

# Inisialisasi riwayat chat di session state jika belum ada
if "messages" not in st.session_state:
    st.session_state.messages = []

# ==============================================================================
# FUNGSI UNTUK MENGHUBUNGKAN KE MODEL GEMINI
# ==============================================================================

@st.cache_resource
def get_model():
    """Menginisialisasi dan mengembalikan model Gemini."""
    return genai.GenerativeModel(
        'gemini-1.5-flash',
        generation_config=genai.types.GenerationConfig(
            temperature=0.4,
            max_output_tokens=500
        )
    )

model = get_model()

@st.cache_resource
def get_chat_session():
    """Memulai sesi chat dengan riwayat awal."""
    initial_context = [
        {"role": "user", "parts": ["saya adalah ahli masak. Saya akan memberikan berbagai macam jenis resep masakan anda inginkan. Jawaban singkat dan jelas. Tolak pertanyaan selain masakan."]},
        {"role": "model", "parts": ["Baik! Saya akan memberikan resep yang anda inginkan."]}
    ]
    return model.start_chat(history=initial_context)

chat_session = get_chat_session()

# ==============================================================================
# MENAMPILKAN RIWAYAT CHAT
# ==============================================================================
# Ini adalah bagian yang akan menampilkan semua pesan yang tersimpan di st.session_state.messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==============================================================================
# PENANGANAN INPUT PENGGUNA
# ==============================================================================

if prompt := st.chat_input("Tanyakan resep masakan..."):
    # Tampilkan input pengguna di chat
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Kirim input ke model Gemini
    with st.spinner("Sedang memproses..."):
        try:
            response = chat_session.send_message(prompt, request_options={"timeout": 60})
            if response and response.text:
                full_response = response.text
            else:
                full_response = "Maaf, saya tidak bisa memberikan balasan."
        except Exception as e:
            full_response = f"Terjadi kesalahan saat berkomunikasi dengan Gemini: {e}"

    # Tampilkan balasan model dan simpan ke riwayat
    with st.chat_message("model"):
        st.markdown(full_response)
    st.session_state.messages.append({"role": "model", "content": full_response})

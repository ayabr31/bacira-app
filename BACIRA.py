import streamlit as st
import cv2
import numpy as np
import exifread
from PIL import Image

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="BACIRA Dataset Contribution", page_icon="📷")

st.title("BACIRA Dataset - Data Contribution Form")
st.markdown("""
Welcome! Help us build a robust dataset for camera identification research.
**Note:** No identifiable faces or private material. Inappropriate content will be rejected.
""")

# --- FONCTIONS DE SÉCURITÉ ET QUALITÉ ---

def verifier_exif(image_file):
    """Vérifie si l'image contient des métadonnées (EXIF)."""
    tags = exifread.process_file(image_file)
    # Si le dictionnaire 'tags' est vide ou presque, c'est souvent une image compressée (WhatsApp, Facebook)
    if not tags or len(tags) < 5:
        return False
    return True

def detecter_visage(image):
    """Utilise OpenCV pour bloquer les images contenant des visages."""
    # Convertir l'image PIL pour OpenCV
    img_array = np.array(image.convert('RGB'))
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    
    # Charger le classifieur de visages (intégré de base dans OpenCV)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    
    return len(faces) > 0 # Retourne True si un visage est détecté

# --- FORMULAIRE UI ---

st.subheader("1. User & Device Information")
col1, col2 = st.columns(2)
with col1:
    full_name = st.text_input("Full Name")
    email = st.text_input("Institutional Email")
with col2:
    device_type = st.selectbox("Device Type", ["Smartphone", "DSLR/Mirrorless", "Webcam"])
    device_model = st.text_input("Exact Model (e.g., iPhone 13 Pro)")

st.subheader("2. Acquisition Conditions")
env = st.selectbox("Environment", ["Indoor", "Outdoor", "Low Light", "Daylight"])

st.subheader("3. Upload Your Data")
uploaded_file = st.file_uploader("Upload an Image (Raw format preferred)", type=['jpg', 'jpeg'])

agreement = st.checkbox("I certify that this image does not contain identifiable faces and is my own work.")

# --- LOGIQUE D'UPLOAD ---

if st.button("Submit Contribution"):
    if not agreement:
        st.error("Please agree to the ethical guidelines before submitting.")
    elif uploaded_file is not None:
        
        with st.spinner("Running security and quality checks..."):
            # 1. Vérification EXIF
            has_exif = verifier_exif(uploaded_file)
            
            # Réinitialiser le pointeur du fichier après la lecture EXIF
            uploaded_file.seek(0) 
            image = Image.open(uploaded_file)
            
            # 2. Vérification Visage
            has_face = detecter_visage(image)
            
        # Résultat des filtres
        if has_face:
            st.error("❌ Upload Blocked: A human face was detected. To respect privacy guidelines, this image cannot be accepted.")
        elif not has_exif:
            st.warning("⚠️ Quality Issue: No camera metadata found. Please upload a raw image directly from your camera, not downloaded from social media.")
        else:
            st.success("✅ Image passed quality checks!")
            st.info("⚙️ (Here we will trigger the Kaggle upload and Supabase insert)")
            
            # ICI on ajoutera le code pour :
            # 1. Envoyer 'uploaded_file' vers Kaggle
            # 2. Envoyer 'full_name', 'device_model', etc. vers Supabase
            
    else:
        st.error("Please upload a file first.")
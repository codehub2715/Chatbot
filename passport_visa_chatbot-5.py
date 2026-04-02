import streamlit as st
import google.generativeai as genai
import base64
import io
from datetime import datetime
from PIL import Image

# ── Gemini API Setup ───────────────────────────────────────────────────────────
GEMINI_API_KEY = "AIzaSyBgcGek1jSGZVjOfJO2uxL9NCSy-qLXhjI"

def ask_gemini(user_message: str) -> str:
    """Call Google Gemini text model."""
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name="gemini-3.1-flash-lite-preview",
            system_instruction=(
                "You are a helpful Visa and Passport Assistant for Indian citizens. "
                "Answer only questions related to Indian passports, visas, travel documents, "
                "fees, processing times, required documents, and related government processes. "
                "Be concise, accurate and friendly. "
                "Format answers using simple HTML only: use <b> for bold and <br> for line breaks. "
                "Do not use markdown asterisks or headers. Do not answer unrelated questions."
            )
        )
        response = model.generate_content(user_message)
        return response.text.strip()
    except Exception as e:
        return f"⚠️ Error connecting to Gemini: {str(e)}"


def extract_passport_details(image_bytes: bytes, mime_type: str) -> str:
    """Use Gemini Vision to extract passport details from image."""
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")

        image_part = {
            "inline_data": {
                "mime_type": mime_type,
                "data": base64.b64encode(image_bytes).decode("utf-8")
            }
        }

        prompt = """You are an OCR expert. Extract ALL readable information from this passport image.
Format the output EXACTLY like this (fill in the values you can read, write 'Not visible' if unclear):

===== PASSPORT DETAILS =====
Surname          : 
Given Name(s)    : 
Nationality      : 
Date of Birth    : 
Sex              : 
Place of Birth   : 
Date of Issue    : 
Date of Expiry   : 
Passport Number  : 
Place of Issue   : 
============================

Only extract what is clearly visible. Do not guess or fabricate any information."""

        response = model.generate_content([prompt, image_part])
        return response.text.strip()
    except Exception as e:
        return f"ERROR: {str(e)}"


def save_details_to_txt(details: str, name: str = "passport") -> bytes:
    """Convert extracted details string to downloadable text file bytes."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = f"Passport Details Extracted\nDate: {timestamp}\n\n{details}\n"
    return content.encode("utf-8")


# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Visa & Passport Assistance", page_icon="🛂", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&family=Sora:wght@400;600;700&display=swap');

html, body, [class*="css"] { font-family:'Nunito',sans-serif; }
.stApp { background:#f0f4f8; min-height:100vh; }
#MainMenu, footer, header { visibility:hidden; }
.block-container { padding-top:0 !important; padding-bottom:100px; max-width:700px; }

.chat-header {
    background:linear-gradient(135deg,#2563eb,#7c3aed);
    padding:18px 24px; display:flex; align-items:center; gap:14px;
    position:sticky; top:0; z-index:100;
    box-shadow:0 2px 12px rgba(37,99,235,0.25);
}
.chat-header-avatar {
    width:46px; height:46px; border-radius:50%;
    background:rgba(255,255,255,0.2);
    display:flex; align-items:center; justify-content:center;
    font-size:1.4rem; flex-shrink:0;
    border:2px solid rgba(255,255,255,0.4);
}
.chat-header-info h2 { color:#fff; margin:0; font-size:1.1rem; font-weight:800; font-family:'Sora',sans-serif; }
.chat-header-info p  { color:rgba(255,255,255,0.75); margin:0; font-size:0.78rem; }
.online-dot { width:9px; height:9px; background:#4ade80; border-radius:50%; display:inline-block; margin-right:5px; }

.chat-area { padding:20px 16px; display:flex; flex-direction:column; gap:6px; }

.bot-row { display:flex; align-items:flex-end; gap:8px; margin-bottom:4px; }
.bot-av {
    width:34px; height:34px; border-radius:50%; flex-shrink:0;
    background:linear-gradient(135deg,#2563eb,#7c3aed);
    display:flex; align-items:center; justify-content:center; font-size:1rem;
    box-shadow:0 2px 8px rgba(37,99,235,0.3);
}
.bot-bubble {
    background:#ffffff;
    border-radius:18px 18px 18px 4px;
    padding:12px 16px; max-width:75%;
    font-size:0.92rem; line-height:1.55; color:#1e293b;
    box-shadow:0 1px 4px rgba(0,0,0,0.08);
}

.user-row { display:flex; align-items:flex-end; justify-content:flex-end; gap:8px; margin-bottom:4px; }
.user-av {
    width:34px; height:34px; border-radius:50%; flex-shrink:0;
    background:linear-gradient(135deg,#f59e0b,#ef4444);
    display:flex; align-items:center; justify-content:center; font-size:1rem;
    box-shadow:0 2px 8px rgba(245,158,11,0.3);
}
.user-bubble {
    background:linear-gradient(135deg,#2563eb,#7c3aed);
    border-radius:18px 18px 4px 18px;
    padding:12px 16px; max-width:75%;
    font-size:0.92rem; line-height:1.55; color:#fff;
    box-shadow:0 2px 8px rgba(37,99,235,0.25);
}

.options-wrap { padding:8px 16px 16px 58px; display:flex; flex-direction:column; gap:8px; }
.options-label { font-size:0.68rem; font-weight:800; letter-spacing:0.1em; text-transform:uppercase; color:#94a3b8; margin-bottom:4px; }

div[data-testid="stButton"] > button {
    background:#ffffff !important; border:1.5px solid #e0e7ff !important;
    border-radius:22px !important; color:#2563eb !important;
    font-family:'Nunito',sans-serif !important; font-size:0.88rem !important;
    font-weight:700 !important; padding:9px 18px !important;
    text-align:left !important; transition:all 0.15s ease !important;
    margin-bottom:4px !important; box-shadow:0 1px 4px rgba(37,99,235,0.08) !important;
    width:100% !important;
}
div[data-testid="stButton"] > button:hover {
    background:linear-gradient(135deg,#eff6ff,#f5f3ff) !important;
    border-color:#2563eb !important; transform:translateY(-1px) !important;
    box-shadow:0 4px 12px rgba(37,99,235,0.15) !important;
}

.doc-card {
    background:#fff; border-radius:14px; padding:16px 18px;
    border:1.5px solid #e0e7ff; box-shadow:0 2px 10px rgba(37,99,235,0.07);
    font-size:0.88rem; color:#1e293b; line-height:1.6; max-width:80%;
}
.doc-card h4 { margin:0 0 10px; font-family:'Sora',sans-serif; font-size:0.95rem; font-weight:700; color:#1e293b; }
.doc-card ul { margin:0; padding-left:18px; }
.doc-card li { margin-bottom:4px; }
.tag-row { display:flex; flex-wrap:wrap; gap:6px; margin-top:12px; }
.tag { border-radius:20px; padding:3px 12px; font-size:0.74rem; font-weight:700; }
.tag-blue   { background:#eff6ff; color:#2563eb; border:1px solid #bfdbfe; }
.tag-amber  { background:#fffbeb; color:#d97706; border:1px solid #fde68a; }
.tag-green  { background:#ecfdf5; color:#059669; border:1px solid #a7f3d0; }
.tag-red    { background:#fef2f2; color:#dc2626; border:1px solid #fecaca; }
.tag-purple { background:#f5f3ff; color:#7c3aed; border:1px solid #ddd6fe; }

/* Save passport special card */
.save-card {
    background: linear-gradient(135deg, #f0f9ff, #f5f3ff);
    border: 2px dashed #a5b4fc;
    border-radius: 18px;
    padding: 20px 22px;
    max-width: 82%;
    font-size: 0.88rem;
    color: #1e293b;
}
.save-card h4 { margin:0 0 8px; color:#2563eb; font-family:'Sora',sans-serif; font-size:0.95rem; }

/* Extracted details box */
.details-box {
    background: #f8fafc;
    border: 1.5px solid #e0e7ff;
    border-radius: 12px;
    padding: 14px 16px;
    font-family: 'Courier New', monospace;
    font-size: 0.8rem;
    color: #1e293b;
    white-space: pre-wrap;
    line-height: 1.7;
    max-width: 82%;
}

div[data-testid="stTextInput"] input {
    border-radius:24px !important; border:2px solid #e0e7ff !important;
    font-family:'Nunito',sans-serif !important; font-size:0.92rem !important;
    background:#fff !important; color:#1e293b !important; padding:10px 18px !important;
}

/* File uploader */
div[data-testid="stFileUploader"] {
    background: #fff !important;
    border: 2px dashed #a5b4fc !important;
    border-radius: 16px !important;
    padding: 12px !important;
}

.footer-note { text-align:center; font-size:0.7rem; color:#cbd5e1; margin-top:6px; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
for k, v in {
    "step": "main_menu",
    "history": [],
    "greeted": False,
    "extracted_details": None,
    "passport_filename": None
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def bot(text):
    st.session_state.history.append(("bot", text))

def user(text):
    st.session_state.history.append(("user", text))

def go(step):
    st.session_state.step = step
    st.rerun()

def render_history():
    st.markdown('<div class="chat-area">', unsafe_allow_html=True)
    for role, text in st.session_state.history:
        if role == "bot":
            st.markdown(f"""
            <div class="bot-row">
              <div class="bot-av">🤖</div>
              <div class="bot-bubble">{text}</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="user-row">
              <div class="user-bubble">{text}</div>
              <div class="user-av">👤</div>
            </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

def bot_bubble_card(title, docs, tags=None, note=None):
    tag_html = ""
    if tags:
        tag_html = '<div class="tag-row">' + "".join(f'<span class="tag {c}">{t}</span>' for t, c in tags) + '</div>'
    note_html = f'<p style="margin:10px 0 0;font-size:0.8rem;color:#64748b;">⚠️ {note}</p>' if note else ""
    items = "".join(f"<li>{d}</li>" for d in docs)
    st.markdown(f"""
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="doc-card"><h4>{title}</h4><ul>{items}</ul>{tag_html}{note_html}</div>
    </div>""", unsafe_allow_html=True)

def back_row(back_step, show_home=True):
    cur = st.session_state.step
    cols = st.columns(3) if show_home else st.columns([1, 2, 3])
    with cols[0]:
        if st.button("⬅️ Back", key=f"bk__{cur}"):
            go(back_step)
    if show_home:
        with cols[1]:
            if st.button("🏠 Main Menu", key=f"hm__{cur}"):
                st.session_state.history = []
                st.session_state.greeted = False
                st.session_state.extracted_details = None
                go("main_menu")
        with cols[2]:
            if st.button("💬 Talk to AI", key=f"ai__{cur}"):
                go("ai_chat")


# ══════════════════════════════════════════════════════════════════════════════
# STICKY HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="chat-header">
  <div class="chat-header-avatar">🛂</div>
  <div class="chat-header-info">
    <h2>Visa & Passport Assistant</h2>
    <p><span class="online-dot"></span>Online · India Travel Documents</p>
  </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# GREETING
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.greeted:
    bot("👋 <b>Hello! Welcome to Visa & Passport Assistance.</b><br>How can I help you today?")
    st.session_state.greeted = True

render_history()

step = st.session_state.step


# ══════════════════════════════════════════════════════════════════════════════
# MAIN MENU
# ══════════════════════════════════════════════════════════════════════════════
if step == "main_menu":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">What would you like help with today?</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="options-wrap"><div class="options-label">Choose a service</div>', unsafe_allow_html=True)
    for label, s in [
        ("📘 Passport Services",            "passport_services"),
        ("✈️ Visa Services",                "visa_services"),
        ("📍 Track My Application",         "track_application"),
        ("🌐 Check Visa Requirements",      "visa_requirements"),
        ("🌍 Countries & Visa-Free Access", "countries_info"),
        ("💰 Fee Calculator",              "fee_calculator"),
        ("❓ FAQ",                          "faq"),
        ("🤖 Talk to AI Assistant",         "ai_chat"),
    ]:
        if st.button(label, key=f"main_{s}"):
            user(label.strip())
            bot(f"Sure! Let me help you with <b>{label.strip()}</b>.")
            go(s)
    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PASSPORT SERVICES  ← Save Passport added here
# ══════════════════════════════════════════════════════════════════════════════
elif step == "passport_services":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">📘 Which <b>Passport Service</b> do you need?</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="options-wrap"><div class="options-label">Select a service</div>', unsafe_allow_html=True)
    for label, s in [
        ("🆕 New Passport",              "new_passport"),
        ("🔄 Passport Renewal",          "renewal"),
        ("🚨 Lost / Damaged Passport",   "lost_passport"),
        ("✏️ Name Change",               "name_change"),
        ("🏠 Address Change",           "address_change"),
        ("🔧 Passport Correction",       "correction"),
        ("⚡ Tatkal Passport",          "tatkal"),
        ("👶 Child / Minor Passport",    "minor_docs"),
        ("💾 Save Passport Details",     "save_passport"),   # ← NEW
    ]:
        if st.button(label, key=f"pp_{s}"):
            user(label.strip())
            if s == "save_passport":
                bot("Sure! I'll help you save your passport details. Please upload your passport image below.")
            else:
                bot(f"Got it! Here are the details for <b>{label.strip()}</b>.")
            go(s)
    st.markdown('</div>', unsafe_allow_html=True)
    back_row("main_menu", show_home=False)


# ══════════════════════════════════════════════════════════════════════════════
# 💾 SAVE PASSPORT DETAILS  — Upload → Gemini Vision → Extract → Download
# ══════════════════════════════════════════════════════════════════════════════
elif step == "save_passport":

    # Step A: show upload prompt as bot bubble
    st.markdown("""
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="save-card">
        <h4>📸 Upload Passport Image</h4>
        Please upload a clear photo or scan of your passport.<br>
        <span style="color:#64748b;font-size:0.82rem;">Supported formats: JPG · JPEG · PNG</span><br>
        <span style="color:#ef4444;font-size:0.8rem;">🔒 Your data is processed locally and not stored on any server.</span>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("<div style='padding-left:58px; margin-top:10px;'>", unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "",
        type=["jpg", "jpeg", "png"],
        key="passport_img_upload",
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        # Show uploaded image as user "bubble" (thumbnail)
        image_bytes = uploaded_file.read()
        mime_type = f"image/{uploaded_file.type.split('/')[-1]}"
        if mime_type == "image/jpg":
            mime_type = "image/jpeg"

        img = Image.open(io.BytesIO(image_bytes))
        col_img, _ = st.columns([2, 3])
        with col_img:
            st.markdown("""
            <div class="user-row" style="margin-bottom:8px;">
              <div style="background:linear-gradient(135deg,#2563eb,#7c3aed);border-radius:14px 14px 4px 14px;padding:6px;max-width:200px;">
            """, unsafe_allow_html=True)
            st.image(img, caption="Your passport image", use_container_width=True)
            st.markdown("</div></div>", unsafe_allow_html=True)

        # Extract button
        if st.button("🔍 Extract & Save Passport Details", key="extract_btn"):
            with st.spinner("🤖 Gemini is reading your passport..."):
                details = extract_passport_details(image_bytes, mime_type)
                st.session_state.extracted_details = details
                st.session_state.passport_filename = uploaded_file.name.rsplit(".", 1)[0]
            st.rerun()

    # Step B: Show extracted details + download
    if st.session_state.extracted_details:
        details = st.session_state.extracted_details

        st.markdown("""
        <div class="bot-row" style="margin-top:12px;">
          <div class="bot-av">🤖</div>
          <div class="bot-bubble">✅ <b>Passport details extracted successfully!</b><br>Here's what I found:</div>
        </div>""", unsafe_allow_html=True)

        # Display the extracted text in a monospace box
        st.markdown(f"""
        <div style="padding-left:50px; margin-top:8px;">
          <div class="details-box">{details}</div>
        </div>""", unsafe_allow_html=True)

        # Download button
        txt_bytes = save_details_to_txt(details, st.session_state.passport_filename or "passport")
        fname = f"{st.session_state.passport_filename or 'passport'}_details.txt"

        st.markdown("<div style='padding-left:50px; margin-top:12px;'>", unsafe_allow_html=True)
        st.download_button(
            label="⬇️ Download Passport Details (.txt)",
            data=txt_bytes,
            file_name=fname,
            mime="text/plain",
            key="download_passport_txt"
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="bot-row" style="margin-top:10px;">
          <div class="bot-av">🤖</div>
          <div class="bot-bubble">📁 Your passport details have been saved to a text file.<br>
          Click the button above to download it. <b>Keep this file safe!</b></div>
        </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    back_row("passport_services")


# ── NEW PASSPORT ───────────────────────────────────────────────────────────────
elif step == "new_passport":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">👤 What is the <b>applicant's age</b>?</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="options-wrap"><div class="options-label">Select age group</div>', unsafe_allow_html=True)
    if st.button("👦 Under 18 (Minor Passport)", key="minor_sel"):
        user("Under 18 — Minor Passport")
        bot("Here are the documents required for a <b>Minor Passport</b>.")
        go("minor_docs")
    if st.button("🧑 18 or Above (Adult Passport)", key="adult_sel"):
        user("18 or Above — Adult Passport")
        bot("Here are the documents required for an <b>Adult Passport</b>.")
        go("adult_docs")
    st.markdown('</div>', unsafe_allow_html=True)
    back_row("passport_services", show_home=False)


# ── ADULT DOCS ─────────────────────────────────────────────────────────────────
elif step == "adult_docs":
    bot_bubble_card("📋 New Passport — Adult (18+)",
        ["Aadhaar Card (original + photocopy)", "PAN Card",
         "Birth Certificate OR 10th Marksheet",
         "Address Proof (Electricity Bill / Rent Agreement)",
         "2 recent Passport-size photographs (white background)"],
        [("⏱ 7–15 Days","tag-blue"),("🚓 Police Verification","tag-amber"),("₹1,500 Normal","tag-green"),("₹3,500 Tatkal","tag-purple")],
        "Apply at passportindia.gov.in and book a Passport Seva Kendra appointment.")
    back_row("new_passport")

elif step == "minor_docs":
    bot_bubble_card("📋 New Passport — Minor (Under 18)",
        ["Birth Certificate (original)", "Aadhaar Card of child",
         "Both Parents' Passport Copy (if available)", "Parents' Aadhaar Card",
         "Passport-size photographs of child"],
        [("⏱ 10–20 Days","tag-blue"),("₹1,000 Normal","tag-green"),("Valid 5 Years","tag-amber")],
        "Both parents must be present at PSK, OR provide a notarized consent affidavit.")
    back_row("new_passport")

elif step == "renewal":
    bot_bubble_card("📋 Passport Renewal",
        ["Old / Expired Passport (original)", "Aadhaar Card",
         "Updated Address Proof (if address changed)", "2 Passport-size photographs"],
        [("⏱ 7–14 Days","tag-blue"),("₹1,500 Normal","tag-green"),("₹3,500 Tatkal","tag-purple")],
        "Apply up to 1 year before expiry. Renew earlier if traveling soon.")
    back_row("passport_services")

elif step == "lost_passport":
    bot_bubble_card("📋 Lost / Damaged Passport",
        ["FIR Copy from nearest police station",
         "Old Passport (if damaged, submit original)",
         "Aadhaar Card", "Address Proof",
         "Affidavit regarding loss (on stamp paper)",
         "2 Passport-size photographs"],
        [("⏱ 15–30 Days","tag-red"),("🚓 Mandatory Police Verification","tag-amber"),("₹3,000 Fee","tag-purple")],
        "File FIR FIRST before applying online.")
    back_row("passport_services")

elif step == "name_change":
    bot_bubble_card("📋 Name Change in Passport",
        ["Old Passport", "Marriage Certificate (for married women)",
         "Gazette Notification OR Court Order (for other changes)",
         "Aadhaar Card (with updated name)", "2 Passport-size photographs"],
        [("⏱ 10–20 Days","tag-blue"),("₹1,500 Fee","tag-green")],
        "Aadhaar must already reflect the new name before applying.")
    back_row("passport_services")

elif step == "address_change":
    bot_bubble_card("📋 Address Change in Passport",
        ["Old Passport",
         "New Address Proof — any one: Aadhaar / Utility Bill / Rent Agreement / Bank Statement",
         "2 Passport-size photographs"],
        [("⏱ 7–14 Days","tag-blue"),("₹1,500 Fee","tag-green")])
    back_row("passport_services")

elif step == "correction":
    bot_bubble_card("📋 Passport Correction (DOB, gender, spelling)",
        ["Old Passport",
         "Supporting document for correction (Birth Certificate / Aadhaar / School Certificate)",
         "2 Passport-size photographs"],
        [("⏱ 10–20 Days","tag-blue"),("₹1,500 Fee","tag-green")],
        "Original documents must match the correction being requested.")
    back_row("passport_services")

elif step == "tatkal":
    bot_bubble_card("📋 Tatkal Passport — Urgent Travel",
        ["All documents as per service type (New / Renewal etc.)",
         "Proof of urgency (travel ticket / medical emergency / employment letter)",
         "Annexure F — Verification Certificate from a Gazetted Officer (if applicable)"],
        [("⏱ 1–3 Working Days","tag-green"),("₹3,500 Fee","tag-purple"),("⚠️ No Pre-Police Verification","tag-amber")],
        "Police verification may still happen post-issuance.")
    back_row("passport_services")


# ══════════════════════════════════════════════════════════════════════════════
# VISA SERVICES
# ══════════════════════════════════════════════════════════════════════════════
elif step == "visa_services":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">✈️ What type of <b>Visa</b> do you need?</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="options-wrap"><div class="options-label">Select visa type</div>', unsafe_allow_html=True)
    for label, s in [
        ("🏖️ Tourist Visa",          "visa_tourist"),
        ("🎓 Student Visa",           "visa_student"),
        ("💼 Work / Employment Visa", "visa_work"),
        ("🤝 Business Visa",          "visa_business"),
        ("🚉 Transit Visa",           "visa_transit"),
        ("👨‍👩‍👧 Family / Dependent Visa", "visa_family"),
        ("🏥 Medical Visa",           "visa_medical"),
        ("📱 e-Visa (Online)",        "visa_evisa"),
    ]:
        if st.button(label, key=f"vis_{s}"):
            user(label.strip())
            bot(f"Here are the documents for <b>{label.strip()}</b>.")
            go(s)
    st.markdown('</div>', unsafe_allow_html=True)
    back_row("main_menu", show_home=False)

elif step == "visa_tourist":
    bot_bubble_card("📋 Tourist Visa — General Documents",
        ["Valid Passport (6+ months validity, 2 blank pages)",
         "Passport-size photographs", "Completed Visa Application Form",
         "Flight Tickets / Itinerary", "Hotel Booking / Accommodation proof",
         "Bank Statement (last 3–6 months)", "ITR / Salary Slips / Employment Letter",
         "Travel Insurance (mandatory for Schengen & some countries)"],
        [("⏱ 5–15 Working Days","tag-blue"),("Fees vary by country","tag-amber")],
        "Requirements vary by destination. Check specific Embassy/Consulate website.")
    back_row("visa_services")

elif step == "visa_student":
    bot_bubble_card("📋 Student Visa",
        ["Valid Passport", "Admission Letter from a recognised university",
         "Proof of tuition fee payment", "Bank Statement (last 6 months)",
         "Scholarship letter (if applicable)", "Academic transcripts & certificates",
         "Statement of Purpose (SOP)", "Language proficiency (IELTS / TOEFL / PTE)",
         "Passport-size photographs"],
        [("⏱ 2–8 Weeks","tag-blue"),("Multi-year validity","tag-green"),("IELTS for UK/Aus/Canada","tag-amber")],
        "Apply 3–4 months before your course start date.")
    back_row("visa_services")

elif step == "visa_work":
    bot_bubble_card("📋 Work / Employment Visa",
        ["Valid Passport (min. 6 months validity)", "Job Offer Letter / Employment Contract",
         "Educational certificates (attested / apostilled)", "Work experience certificates",
         "Medical fitness certificate", "Police Clearance Certificate (PCC)",
         "Passport-size photographs", "Bank Statement (last 3 months)"],
        [("⏱ 2–8 Weeks","tag-blue"),("Employer sponsorship needed","tag-amber"),("PCC mandatory","tag-red")],
        "Many countries require employer sponsorship before applying.")
    back_row("visa_services")

elif step == "visa_business":
    bot_bubble_card("📋 Business Visa",
        ["Valid Passport", "Business Invitation Letter from host company",
         "Company registration / GST certificate", "Bank Statement (last 6 months)",
         "ITR (last 2 years)", "Cover letter stating purpose of visit",
         "Passport-size photographs"],
        [("⏱ 5–10 Working Days","tag-blue"),("Short-stay 30–90 days","tag-green")])
    back_row("visa_services")

elif step == "visa_transit":
    bot_bubble_card("📋 Transit Visa",
        ["Valid Passport", "Confirmed onward ticket to final destination",
         "Visa for destination country (if applicable)",
         "Passport-size photographs", "Proof of accommodation (if overnight transit)"],
        [("⏱ 1–5 Working Days","tag-green"),("24–72 hr validity","tag-amber")],
        "Many countries offer Airside Transit Visa (DATV) if staying in international zone.")
    back_row("visa_services")

elif step == "visa_family":
    bot_bubble_card("📋 Family / Dependent Visa",
        ["Valid Passport", "Sponsor's valid visa / residence permit copy",
         "Relationship proof (Marriage Certificate / Birth Certificate)",
         "Sponsor's Bank Statement & pay slips",
         "Accommodation proof in destination country", "Passport-size photographs"],
        [("⏱ 2–6 Weeks","tag-blue"),("Sponsor required","tag-amber")])
    back_row("visa_services")

elif step == "visa_medical":
    bot_bubble_card("📋 Medical Visa",
        ["Valid Passport", "Letter from Indian doctor recommending treatment abroad",
         "Appointment letter from hospital abroad",
         "Proof of medical condition (reports, prescriptions)",
         "Proof of funds for treatment", "Bank Statement", "Passport-size photographs"],
        [("⏱ 3–7 Working Days","tag-blue"),("Attendant visa available","tag-green")],
        "1 or 2 attendants can apply for a Medical Attendant Visa.")
    back_row("visa_services")

elif step == "visa_evisa":
    bot_bubble_card("📋 e-Visa — General Requirements",
        ["Valid Passport (scanned copy — first & last page)",
         "Scanned passport-size photograph", "Return flight ticket",
         "Hotel booking / accommodation proof",
         "Credit / Debit card for online fee payment"],
        [("⚡ 24–72 Hour approval","tag-green"),("180+ countries","tag-blue"),("No Embassy visit","tag-purple")],
        "Countries offering e-Visa to Indians: UAE, Turkey, Sri Lanka, Vietnam, Kenya, Cambodia, and more.")
    back_row("visa_services")


# ══════════════════════════════════════════════════════════════════════════════
# TRACK APPLICATION
# ══════════════════════════════════════════════════════════════════════════════
elif step == "track_application":
    bot_bubble_card("📍 How to Track Your Application",
        ["Visit passportindia.gov.in", "Click 'Track Application Status'",
         "Enter your File Number (from acknowledgement receipt)",
         "Enter your Date of Birth", "Click Submit to see current status"],
        [("🔢 File Number Required","tag-blue"),("📱 SMS: STATUS to 9704100100","tag-green")])
    st.markdown("""
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="doc-card"><h4>📊 Status Meanings</h4><ul>
        <li><b>Submitted</b> — Application received</li>
        <li><b>Pending</b> — Under review at PSK</li>
        <li><b>Police Verification Initiated</b> — PV in progress</li>
        <li><b>Police Verification Done</b> — PV completed</li>
        <li><b>Granted</b> — Passport dispatched 🎉</li>
        <li><b>Returned</b> — Unable to deliver, contact PSK</li>
      </ul></div>
    </div>""", unsafe_allow_html=True)
    back_row("main_menu")


# ══════════════════════════════════════════════════════════════════════════════
# VISA REQUIREMENTS
# ══════════════════════════════════════════════════════════════════════════════
elif step == "visa_requirements":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">🌐 Which <b>country</b> do you want visa requirements for?</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="options-wrap"><div class="options-label">Select destination</div>', unsafe_allow_html=True)
    for label, s in [
        ("🇺🇸 USA", "req_usa"), ("🇬🇧 United Kingdom", "req_uk"),
        ("🇨🇦 Canada", "req_canada"), ("🇦🇺 Australia", "req_australia"),
        ("🇸🇬 Singapore", "req_singapore"), ("🇦🇪 UAE (Dubai)", "req_uae"),
        ("🇹🇭 Thailand", "req_thailand"), ("🇪🇺 Schengen (Europe)", "req_schengen"),
    ]:
        if st.button(label, key=f"req_{s}"):
            user(label.strip())
            bot(f"Here are the visa requirements for <b>{label.strip()}</b>.")
            go(s)
    st.markdown('</div>', unsafe_allow_html=True)
    back_row("main_menu", show_home=False)

elif step == "req_usa":
    bot_bubble_card("🇺🇸 USA Visa (B1/B2)",
        ["Valid Indian Passport (6+ months validity)", "DS-160 Online Nonimmigrant Visa Application",
         "Visa fee payment ($185 for B1/B2)", "Appointment at US Embassy / Consulate",
         "Financial proof (Bank statements, ITR)", "Employment letter / Business proof",
         "Strong ties to India (property, family, job)"],
        [("⏱ 2–6 Weeks","tag-blue"),("$185 Fee","tag-amber"),("Interview Required","tag-red")],
        "Visa refusal rates for India are ~35%. Showing strong ties to India is critical.")
    back_row("visa_requirements")

elif step == "req_uk":
    bot_bubble_card("🇬🇧 UK Standard Visitor Visa",
        ["Valid Indian Passport", "UK Visa Application (gov.uk/apply-uk-visa)",
         "Biometrics at VFS Global", "Bank statements (last 6 months, min £1,000+)",
         "Accommodation proof in UK", "Travel itinerary & return flight",
         "TB test results (if applicable)"],
        [("⏱ 3 Weeks","tag-blue"),("£115 Fee","tag-amber"),("VFS Biometrics Required","tag-purple")])
    back_row("visa_requirements")

elif step == "req_canada":
    bot_bubble_card("🇨🇦 Canada Temporary Resident Visa",
        ["Valid Passport", "Online IMM 5257 Application",
         "Biometrics (BIR — Biometric Instruction Letter)",
         "Financial proof (Bank statement, ITR)", "Employment / Business proof",
         "Purpose of visit letter", "Photos per IRCC specifications"],
        [("⏱ 3–8 Weeks","tag-blue"),("CAD $100 Fee","tag-amber"),("Biometrics CAD $85 extra","tag-purple")])
    back_row("visa_requirements")

elif step == "req_australia":
    bot_bubble_card("🇦🇺 Australia Visitor Visa (Subclass 600)",
        ["Valid Passport", "Online application via ImmiAccount",
         "Health examination (if required)", "Financial capacity proof",
         "Character certificate", "Travel insurance", "Return flight tickets"],
        [("⏱ 2–4 Weeks","tag-blue"),("AUD $145 Fee","tag-amber")])
    back_row("visa_requirements")

elif step == "req_singapore":
    bot_bubble_card("🇸🇬 Singapore Tourist Visa",
        ["Valid Passport", "Visa via registered travel agent",
         "Recent passport-size photos", "Bank statement (last 3 months)",
         "Confirmed flight ticket", "Hotel booking"],
        [("⏱ 3–5 Working Days","tag-green"),("SGD $30 Fee","tag-amber"),("Visa-on-Arrival NOT available","tag-red")])
    back_row("visa_requirements")

elif step == "req_uae":
    bot_bubble_card("🇦🇪 UAE e-Visa",
        ["Valid Indian Passport (6+ months validity)",
         "Online e-Visa via UAE ICP portal OR through airline",
         "Passport-size photograph", "Return flight ticket",
         "Hotel booking", "Travel insurance (recommended)"],
        [("⏱ 24–72 Hours","tag-green"),("AED 250–350 Fee","tag-amber"),("30-day e-Visa","tag-blue")])
    back_row("visa_requirements")

elif step == "req_thailand":
    bot_bubble_card("🇹🇭 Thailand Visa / Visa-on-Arrival",
        ["Valid Passport", "Thailand e-Visa OR Visa-on-Arrival",
         "Passport-size photograph", "Return ticket proof",
         "Hotel booking", "THB 10,000 cash per person (for VoA)"],
        [("⏱ VoA: On Arrival","tag-green"),("THB 2,000 VoA Fee","tag-amber"),("30-day stay","tag-blue")])
    back_row("visa_requirements")

elif step == "req_schengen":
    bot_bubble_card("🇪🇺 Schengen Visa (26 European Countries)",
        ["Valid Indian Passport (3+ months beyond stay)", "Visa application form",
         "Biometrics at VFS / Embassy", "Travel insurance (min €30,000 coverage)",
         "Flight itinerary (round trip)", "Hotel booking for all nights",
         "Bank statements (last 6 months)", "ITR last 2 years",
         "Leave approval letter (if employed)"],
        [("⏱ 2–4 Weeks","tag-blue"),("€90 Fee","tag-amber"),("26 Countries","tag-green"),("Biometrics Required","tag-purple")],
        "Apply to the Embassy of the country you stay the longest in. Apply 1–3 months in advance.")
    back_row("visa_requirements")


# ══════════════════════════════════════════════════════════════════════════════
# COUNTRIES INFO
# ══════════════════════════════════════════════════════════════════════════════
elif step == "countries_info":
    st.markdown("""
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="doc-card">
        <h4>✅ Visa-Free Countries</h4>
        <ul><li>🇧🇹 Bhutan</li><li>🇳🇵 Nepal</li><li>🇲🇻 Maldives</li><li>🇯🇲 Jamaica</li>
        <li>🇫🇯 Fiji</li><li>🇸🇧 Solomon Islands</li><li>🇹🇹 Trinidad & Tobago</li></ul>
        <div class="tag-row"><span class="tag tag-green">No visa needed</span></div>
      </div>
    </div>
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="doc-card">
        <h4>🕐 Visa on Arrival Countries</h4>
        <ul><li>🇹🇭 Thailand</li><li>🇮🇩 Indonesia (Bali)</li><li>🇯🇴 Jordan</li>
        <li>🇲🇲 Myanmar</li><li>🇰🇭 Cambodia</li><li>🇱🇰 Sri Lanka (ETA)</li><li>🇹🇿 Tanzania</li></ul>
        <div class="tag-row"><span class="tag tag-amber">Visa on Arrival</span></div>
      </div>
    </div>
    <div class="bot-row" style="align-items:flex-start;">
      <div class="bot-av">🤖</div>
      <div class="doc-card">
        <h4>📱 e-Visa Countries</h4>
        <ul><li>🇦🇪 UAE</li><li>🇹🇷 Turkey</li><li>🇻🇳 Vietnam</li><li>🇰🇪 Kenya</li>
        <li>🇷🇼 Rwanda</li><li>🇬🇪 Georgia</li><li>🇿🇦 South Africa</li><li>🇪🇹 Ethiopia</li></ul>
        <div class="tag-row"><span class="tag tag-purple">e-Visa available</span></div>
      </div>
    </div>""", unsafe_allow_html=True)
    back_row("main_menu")


# ══════════════════════════════════════════════════════════════════════════════
# FEE CALCULATOR
# ══════════════════════════════════════════════════════════════════════════════
elif step == "fee_calculator":
    bot_bubble_card("💰 Indian Passport Fees (2024–25)",
        ["New Passport — Adult (36 pages): ₹1,500 Normal · ₹3,500 Tatkal",
         "New Passport — Adult (60 pages): ₹2,000 Normal · ₹4,000 Tatkal",
         "New Passport — Minor: ₹1,000 Normal · ₹3,000 Tatkal",
         "Renewal / Re-issue: ₹1,500 Normal · ₹3,500 Tatkal",
         "Lost Passport: ₹3,000 Normal · ₹5,000 Tatkal",
         "Police Clearance Certificate (PCC): ₹500",
         "Passport Correction: ₹1,500 Normal"],
        [("Fees subject to change","tag-blue"),("Verify at passportindia.gov.in","tag-amber")])
    back_row("main_menu")


# ══════════════════════════════════════════════════════════════════════════════
# FAQ
# ══════════════════════════════════════════════════════════════════════════════
elif step == "faq":
    faqs = [
        ("How long is an Indian passport valid?", "Adult: 10 years · Minor (under 18): 5 years."),
        ("Can I apply for passport online?", "Yes! Apply at passportindia.gov.in — fill form, pay online, book PSK appointment."),
        ("When should I renew?", "You can renew up to 1 year before expiry. Renew earlier if traveling soon."),
        ("What is Tatkal passport?", "Tatkal is an expedited service delivering passport in 1–3 working days at extra fee."),
        ("Is Aadhaar mandatory?", "Aadhaar is strongly recommended as address + ID proof, but not strictly mandatory."),
        ("How do I track my application?", "Visit passportindia.gov.in > Track Application Status, or SMS STATUS to 9704100100."),
        ("How many blank pages are needed?", "Minimum 2 blank pages. USA & UK recommend 3–4."),
    ]
    for q, a in faqs:
        st.markdown(f"""
        <div class="bot-row" style="align-items:flex-start;">
          <div class="bot-av">🤖</div>
          <div class="bot-bubble"><b>❓ {q}</b><br><span style="font-weight:400;">{a}</span></div>
        </div>""", unsafe_allow_html=True)
    back_row("main_menu")


# ══════════════════════════════════════════════════════════════════════════════
# AI CHAT  (Gemini powered)
# ══════════════════════════════════════════════════════════════════════════════
elif step == "ai_chat":
    st.markdown("""
    <div class="bot-row">
      <div class="bot-av">🤖</div>
      <div class="bot-bubble">🤖 <b>Gemini AI Assistant</b> — Ask me anything about passports & visas!</div>
    </div>""", unsafe_allow_html=True)

    user_input = st.text_input("", placeholder="e.g. How to apply for Schengen visa? What documents for Dubai?", key="ai_input_field")
    col1, col2 = st.columns(2)
    with col1:
        send = st.button("💬 Send", key="ai_send_btn")
    with col2:
        if st.button("🏠 Main Menu", key="ai_home_btn"):
            st.session_state.history = []
            st.session_state.greeted = False
            go("main_menu")

    if send and user_input.strip():
        user(user_input.strip())
        with st.spinner("🤖 Gemini is thinking..."):
            r = ask_gemini(user_input.strip())
        bot(r)
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(
    '<div class="footer-note">🛂 Visa & Passport Assistance · Internship Project · '
    'Verify info at official sources · 🔒 Images are not stored</div>',
    unsafe_allow_html=True
)
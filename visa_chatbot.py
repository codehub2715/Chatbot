import streamlit as st
import google.generativeai as genai
import time
from PIL import Image

# ---------------- CONFIG ----------------
genai.configure(api_key="AIzaSyBgcGek1jSGZVjOfJO2uxL9NCSy-qLXhjI")
model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
system_instruction=(
                "You are a helpful Visa and Passport Assistant for Indian citizens. "
                "Answer only questions related to Indian passports, visas, travel documents, "
                "fees, processing times, required documents, and related government processes. "
                "Be concise, accurate and friendly. "
                "Format answers using simple HTML only: use <b> for bold and <br> for line breaks. "
                "Do not use markdown asterisks or headers. Do not answer unrelated questions."
)

st.set_page_config(page_title="Visa Assistant", page_icon="🌍", layout="centered")

# ---------------- CSS ----------------
st.markdown("""
<style>

/* Sticky Header */
.sticky-header {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    background: #ece5dd;
    padding: 15px;
    font-size: 28px;
    font-weight: bold;
    z-index: 1000;
    border-bottom: 1px solid #ddd;
}

/* Add spacing so chat doesn't go under header */
.chat-container {
    margin-top: 80px;
}

</style>
""", unsafe_allow_html=True)
# ---------------- CSS ----------------
st.markdown("""
<style>
.chat-container {
    max-width: 700px;
    margin: auto;
    padding: 10px;
}

/* USER MESSAGE */
.user-msg {
    background: #dcf8c6;
    padding: 10px 14px;
    border-radius: 12px;
    margin: 6px;
    margin-left: auto;
    width: fit-content;
    max-width: 75%;
    font-size: 14px;
}

/* BOT MESSAGE */
.bot-msg {
    background: #ffffff;
    padding: 10px 14px;
    border-radius: 12px;
    margin: 6px;
    margin-right: auto;
    width: fit-content;
    max-width: 75%;
    font-size: 14px;
    border: 1px solid #eee;
}

/* OPTION BUTTON STYLE */
.option-btn button {
    width: 100%;
    border-radius: 20px;
    margin-top: 5px;
    background-color: #f1f5f9;
    color: black;
    border: none;
}

/* CHAT BACKGROUND */
.stApp {
    background-color: #ece5dd;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
button {
    border-radius: 20px !important;
    height: 45px !important;
    font-weight: 500 !important;
}
</style>
""", unsafe_allow_html=True)
# ---------------- quiek reply CSS ----------------
st.markdown("""
<style>
.quick-reply-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 10px 0;
}

.quick-reply-container button {
    background-color: #ffffff;
    border: 1px solid #ddd;
    border-radius: 18px;
    padding: 6px 12px;
    font-size: 13px;
    cursor: pointer;
}

.quick-reply-container button:hover {
    background-color: #f1f5f9;
}
</style>
""", unsafe_allow_html=True)
#-------------
st.markdown("""
<style>
button {
    border-radius: 20px !important;
    padding: 8px 12px !important;
    font-size: 13px !important;
    border: 1px solid #ddd !important;
    background-color: #ffffff !important;
}

button:hover {
    background-color: #f1f5f9 !important;
}
</style>
""", unsafe_allow_html=True)
#-------------
st.markdown("""
<style>

/* Chat input container */
[data-testid="stChatInput"] {
    position: fixed;
    bottom: 15px;
    left: 50%;
    transform: translateX(-50%);
    width: 60%;
    background: #ffffff;
    padding: 6px 10px;
    border-radius: 40px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    border: 1px solid #ddd;
}

/* Input text */
[data-testid="stChatInput"] textarea {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    font-size: 15px !important;
}

/*PERFECT CIRCLE BUTTON */
[data-testid="stChatInput"] button {
    background-color: white !important;
    
    /* Perfect circle */
    width: 40px !important;
    height: 40px !important;
    min-width: 40px !important;
    min-height: 40px !important;
    
    border-radius: 50% !important;
    
    /* Center icon */
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;

    padding: 0 !important;
}

/* Arrow icon */
[data-testid="stChatInput"] button svg {
    width: 18px !important;
    height: 18px !important;
    color: black !important;
}

/* Hover */
[data-testid="stChatInput"] button:hover {
    background-color: #222 !important;
}

</style>
""", unsafe_allow_html=True)
#--------- avtar
st.markdown("""
<style>
.chat-row {
    display: flex;
    align-items: flex-end;
    margin: 8px 0;
}

/* BOT SIDE */
.bot-row {
    justify-content: flex-start;
}

.bot-avatar {
    width: 35px;
    height: 35px;
    border-radius: 50%;
    margin-right: 8px;
}

.bot-msg {
    background: #ffffff;
    padding: 10px 14px;
    border-radius: 12px;
    border: 1px solid #eee;
    max-width: 70%;
}

/* USER SIDE */
.user-row {
    justify-content: flex-end;
}

.user-avatar {
    width: 35px;
    height: 35px;
    border-radius: 50%;
    margin-left: 8px;
}

.user-msg {
    background: #dcf8c6;
    padding: 10px 14px;
    border-radius: 12px;
    max-width: 70%;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION ----------------
def init_session():
    defaults = {
        "messages": [],
        "stage": "start",
        "user_data": {}
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ---------------- UTIL ----------------
def add_msg(role, text):
    st.session_state.messages.append({"role": role, "content": text})

def typing_effect():
    with st.spinner("Assistant is typing..."):
        time.sleep(1)
def user_say(text):
    st.session_state.history.append(("user", text))
#------helper----
def bot_say(text):
    """ONLY for welcome message and AI chat replies — shows as chat bubble."""
    st.session_state.history.append(("bot", text))

# HEADER
st.markdown("""
<div class="sticky-header">
💬 Visa & Passport Assistant
</div>
""", unsafe_allow_html=True)

# INITIAL MESSAGE
if len(st.session_state.messages) == 0:
    add_msg("assistant", """👋 Welcome to Visa & Passport Assistance  

How can I help you today?""")

st.markdown('<div class="chat-container">', unsafe_allow_html=True)
# DISPLAY MESSAGE
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for msg in st.session_state.messages:
    
    if msg["role"] == "assistant":
        st.markdown(f"""
        <div class="chat-row bot-row">
            <img src="https://cdn-icons-png.flaticon.com/512/4712/4712109.png" class="bot-avatar">
            <div class="bot-msg">{msg["content"]}</div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div class="chat-row user-row">
            <div class="user-msg">{msg["content"]}</div>
            <img src="https://cdn-icons-png.flaticon.com/512/3135/3135715.png" class="user-avatar">
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

#BUTTON UI
def quick_replies(options, cols=3):
    rows = [options[i:i+cols] for i in range(0, len(options), cols)]

    for row in rows:
        columns = st.columns(len(row))
        for i, opt in enumerate(row):
            with columns[i]:
                if st.button(opt, key=f"qr_{opt}"):
                    handle_input(opt)

#CORE LOGIC
def handle_input(user_input):
    add_msg("user", user_input)
    typing_effect()

    stage = st.session_state.stage
    reply = ""

    try:
        # -------- MAIN MENU --------
        if stage == "start":
            if "Passport" in user_input:
                st.session_state.stage = "passport"
                reply = "📘 Which passport service do you need?"

            elif "Visa" in user_input:
                st.session_state.stage = "visa"
                reply = "🛂 What type of visa do you need?"

            elif "Track" in user_input:
                reply = "📍 Tracking feature coming soon..."

            elif "Requirements" in user_input:
                reply = "📋 Visa requirements feature coming soon..."

            elif "AI" in user_input:
                st.session_state.stage = "ai"
                reply = "🤖 AI Agent activated!"

            else:
                reply = "Please choose a valid option."

#----------------------- PASSPORT MENU ----------------------------------------------------
        elif stage == "passport":
            if "New" in user_input:
                st.session_state.stage = "age"
                reply = "🆕 What is the applicant age?"

            elif "Renewal" in user_input:
                st.session_state.stage = "done"
                reply = """🔄 Passport Renewal:

📄 Required Documents:
• Old Passport  
• Aadhaar Card  
• Address Proof  
• Passport size photos  

⏳ Processing Time: 5–10 days  
🚓 Police verification (if required)

Click below for AI help 👇"""

            elif "Lost" in user_input:
                st.session_state.stage = "done"
                reply = """❌ Lost Passport:

📄 Required Documents:
• FIR Copy  
• Aadhaar Card  
• Birth Proof  
• Affidavit  

⏳ Processing Time: 10–20 days  
🚓 Police verification mandatory  

Click below for AI help 👇"""

            elif "Name" in user_input:
                st.session_state.stage = "done"
                reply = """✏️ Name Change in Passport:

📄 Required Documents:
• Gazette Notification  
• Aadhaar Card  
• Old Passport  
• Marriage Certificate (if applicable)  

⏳ Processing Time: 7–15 days  

Click below for AI help 👇"""

            elif "Address" in user_input:
                st.session_state.stage = "done"
                reply = """🏠 Address Change:

📄 Required Documents:
• Aadhaar Card  
• Electricity Bill / Rent Agreement  
• Old Passport  

⏳ Processing Time: 5–10 days  

Click below for AI help 👇"""

            elif "Correction" in user_input:
                st.session_state.stage = "done"
                reply = """⚠️ Passport Correction:

📄 Required Documents:
• Supporting Proof (DOB / Name / Address)  
• Aadhaar Card  
• Old Passport  

⏳ Processing Time: 5–12 days  

Click below for AI help 👇"""

            elif "Save Passport" in user_input:
                st.session_state.stage = "upload_image"
                reply = "📤 Please upload your passport image (.jpg / .png / .jpeg)"
            
            else:
                reply = "Please choose valid option."

        #  AGE 
        elif stage == "age":

        # check minor
            if "Under" in user_input:
                st.session_state.stage = "done"
                reply = """📄 Documents required for Minor Passport:

• Birth Certificate  
• Parents Passport Copy  
• Aadhaar Card  
• Passport size photos 

⏳ Processing Time: 10–20 days 

Click below for AI help 👇"""

            # THEN check adult
            elif "18 or Above" in user_input:
                st.session_state.stage = "done"
                reply = """📄 Documents required for New Passport (Adult):

• Aadhaar Card  
• PAN Card  
• Birth Certificate OR 10th Marksheet  
• Address Proof  
• Passport size photos 

⏳ Processing Time: 7–15 days  
🚓 Police verification may be required  

Click below for AI help 👇"""

            else:
                reply = "Please choose valid option."

#-------------------------Visa ---------------------------------------------------
        elif stage == "visa":
            if "Tourist" in user_input:
                st.session_state.stage = "visa_country"
                st.session_state.user_data["visa_type"] = "Tourist"
                reply = "🌍 Which country are you applying for?"

            elif "Student" in user_input:
                st.session_state.stage = "visa_country"
                st.session_state.user_data["visa_type"] = "Student"
                reply = "🎓 Which country?"

            elif "Work" in user_input:
                st.session_state.stage = "visa_country"
                st.session_state.user_data["visa_type"] = "Work"
                reply = "💼 Which country?"

            else:
                    reply = "Please choose valid option."
        elif stage == "visa_country":
                visa_type = st.session_state.user_data.get("visa_type", "")
                country = user_input
                st.session_state.stage = "done"

                reply = f"""
                📄{visa_type} Visa for {country}:
        
📄 Required Documents:

• Valid Passport  
• Application Form  
• Photos  
• Bank Statement  
• Travel Proof  

⏳ Processing: 2–6 weeks  

👉 Click below for AI help
"""
            

#------------------------- AFTER DOCS ----------------------------------------------------
        elif stage == "done":
            if "AI" in user_input:
                st.session_state.stage = "ai"
                reply = "AI Agent ready!"
            else:
                reply = "Click 'Talk to Agent' to continue."

#------------------------ AI MODE ----------------------------------------------------
        elif stage == "ai":
    
            short_prompt = f"""
                "You are a helpful Visa and Passport Assistant for Indian citizens. "
                "Answer only questions related to Indian passports, visas, travel documents, "
                "fees, processing times, required documents, and related government processes. "
                "Be concise, accurate and friendly. "
                "Format answers using simple HTML only: use <b> for bold and <br> for line breaks. "
                "Do not use markdown asterisks or headers. Do not answer unrelated questions."
            )
            Question: {user_input}
            """
            
            response = model.generate_content(short_prompt)
            reply = response.text

    except Exception as e:
        reply = f"⚠ Error: {str(e)}"

    add_msg("assistant", reply)
    st.rerun()

# ---------------- DYNAMIC BUTTONS ----------------
# -------- START --------
if st.session_state.stage == "start":
    quick_replies([
        "Passport ",
        "Visa Services",
        "Track Application",
        "Check Visa Requirements",
        "Talk to Agent(AI)"
    ],cols=2)



# -------- PASSPORT --------
elif st.session_state.stage == "passport":
    quick_replies([
        "New Passport",
        "Passport Renewal",
        "Lost Passport",
        "Name Change",
        "Address Change",
        "Passport Correction",
        "Save Passport Details"
    ],cols=4)

# -------- AGE --------
elif st.session_state.stage == "age":
    quick_replies([
        "Under 18 (Minor Passport)",
        "18 or Above (Adult Passport)"
    ])
#---------File upload--------
elif st.session_state.stage == "upload_image":

    uploaded_file = st.file_uploader("Upload Passport Image",type=["jpg","jpeg","png"])

    if uploaded_file:
        image = Image.open(uploaded_file)

        st.image(image, caption="Uploaded Passport", width=250)

        with st.spinner("Extracting passport details..."):

            prompt = """
            Extract passport details from this image.

            Return in this format:

            Name:
            Passport Number:
            Nationality:
            Date of Birth:
            Expiry Date:
            """

            response = model.generate_content([prompt, image])

            text = response.text

        st.text_area("Extracted Details", text)

        with open("passport_details.txt","w") as f:
            f.write(text)
        st.success("✅ Passport details saved successfully")

        st.download_button(
            "Download Passport Details",
            text,
            file_name="passport_details.txt"
        )

# -------- DONE --------
elif st.session_state.stage == "done":
    quick_replies(["Talk to Agent(AI)"])

#---------Visa--------
elif st.session_state.stage == "visa":

    quick_replies([
        "Tourist Visa",
        "Student Visa",
        "Work Visa"
    ])
elif st.session_state.stage == "visa_country":
    quick_replies([
        "USA 🇺🇸",
        "Canada 🇨🇦",
        "UK 🇬🇧",
        "Australia 🇦🇺"
    ])
    
# ---------------- CHAT INPUT ----------------
user_text = st.chat_input("Ask anything...")
if user_text:
    handle_input(user_text)
# ---------------- FOOTER ----------------
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.stage = "start"
        st.rerun()

with col2:
    if st.button("Reset"):
        st.session_state.clear()
        st.rerun()

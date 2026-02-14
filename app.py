import streamlit as st
import json
import os
from groq import Groq
from dotenv import load_dotenv
import datetime

# Load environment variables
load_dotenv()

# Initialize Groq Client
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = None
if GROQ_API_KEY:
    try:
        client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        st.error(f"Error initializing Groq client: {e}")

# --- Constants & Config ---
DATA_FILE = "user_data.json"
MODEL_NAME = "llama-3.3-70b-versatile"

st.set_page_config(
    page_title="StyleSense AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Aesthetics ---
def apply_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
            color: #e0e0e0;
            background-color: #0e0e0e;
        }
        
        /* Main background - Deep Dark */
        .stApp {
            background-color: #050505;
            background-image: radial-gradient(circle at 50% 50%, #1a1a1a 0%, #000000 100%);
        }
        
        /* Sidebar styling - Dark Grey */
        section[data-testid="stSidebar"] {
            background-color: #111;
            border-right: 2px solid #00ffcc; /* Neon Cyan Border */
        }
        
        /* Headings - High Contrast Neon */
        h1, h2, h3 {
            color: #ffffff;
            font-weight: 700;
            letter-spacing: 1px;
        }
        
        h1 {
            background: -webkit-linear-gradient(45deg, #00ffcc, #ff00ff); /* Cyan to Magenta */
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 3.5rem !important;
            padding-bottom: 20px;
            text-shadow: 0px 0px 10px rgba(0, 255, 204, 0.3);
        }
        
        h2, h3 {
             color: #ff00ff; /* Neon Magenta */
             text-shadow: 0px 0px 5px rgba(255, 0, 255, 0.3);
        }

        /* Buttons - Neon glow */
        .stButton button {
            background: #000;
            color: #00ffcc;
            border: 2px solid #00ffcc;
            border-radius: 30px;
            padding: 12px 28px;
            font-weight: 700;
            font-size: 1.1rem;
            transition: all 0.3s ease;
            box-shadow: 0 0 10px rgba(0, 255, 204, 0.2);
            text-transform: uppercase;
        }
        .stButton button:hover {
            transform: translateY(-3px);
            background: #00ffcc;
            color: #000;
            box-shadow: 0 0 20px rgba(0, 255, 204, 0.6);
        }

        /* Inputs - Dark with Neon Focus */
        .stTextInput input, .stSelectbox div[data-baseweb="select"], .stTextArea textarea {
            background-color: #1a1a1a;
            color: #fff;
            border-radius: 15px;
            border: 2px solid #333;
            padding: 12px;
        }
        
        .stTextInput input:focus, .stSelectbox div[data-baseweb="select"]:focus-within, .stTextArea textarea:focus {
            border-color: #ff00ff; /* Neon Magenta Focus */
            box-shadow: 0 0 10px rgba(255, 0, 255, 0.4);
        }
        
        /* Cards/Containers - Dark Glass */
        .css-1r6slb0, .css-12oz5g7, div.stMarkdown, div[data-testid="stExpander"] { 
            background: rgba(30, 30, 30, 0.8);
            backdrop-filter: blur(12px);
            border-radius: 20px;
            padding: 20px;
            border: 1px solid #333;
            box-shadow: 0 4px 6px rgba(0,0,0,0.5);
        }
        
        /* Selectbox specific text color fix */
        div[data-baseweb="select"] span {
            color: #fff;
        }
        
        /* Success/Info Alerts - High Contrast */
        .stSuccess {
             border-left: 5px solid #00ffcc;
             background-color: #00221a;
             color: #00ffcc;
        }
        .stInfo {
             border-left: 5px solid #ff00ff;
             background-color: #220022;
             color: #ff00ff;
        }

        </style>
    """, unsafe_allow_html=True)

apply_custom_css()

# --- Data Management ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"users": {}}
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"users": {}}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def register_user(username, password):
    data = load_data()
    if username in data["users"]:
        return False, "Username already exists!"
    data["users"][username] = {"password": password, "history": []}
    save_data(data)
    return True, "Registration successful! Please login."

def authenticate_user(username, password):
    data = load_data()
    if username in data["users"] and data["users"][username]["password"] == password:
        return True
    return False

# --- AI Generation Helper ---
def generate_content(prompt):
    if not client:
        return "⚠️ Groq API Client not initialized. Please check your API Key in .env file."
    
    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are StyleSense, a high-end fashion AI assistant. You provide chic, personalized, and trend-aware advice. Your tone is helpful, stylish, and engaging."},
                {"role": "user", "content": prompt}
            ],
            model=MODEL_NAME,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating content: {e}"

# --- Localization (Simple Dict for UI Labels) ---
LANGUAGES = {
    "English": {
        "welcome": "Welcome to StyleSense",
        "home_desc": "Your Personal AI Fashion Stylist. Discover your style, plan your outfits, and own every look.",
        "input_label": "Enter a topic...",
        "generate_btn": "Generate Magic ✨",
        "login_title": "Login to your Style Hub",
        "signup_title": "Join the Fashion Community",
    },
    "Spanish": {
        "welcome": "Bienvenido a StyleSense",
        "home_desc": "Tu Estilista de Moda Personal AI. Descubre tu estilo, planifica tus outfits y domina cada look.",
        "input_label": "Ingresa un tema...",
        "generate_btn": "Generar Magia ✨",
        "login_title": "Inicia sesión en tu Style Hub",
        "signup_title": "Únete a la Comunidad de Moda",
    },
    "Hindi": {
        "welcome": "StyleSense में आपका स्वागत है",
        "home_desc": "आपका व्यक्तिगत AI फैशन स्टाइलिस्ट। अपनी शैली खोजें, अपने आउटफिट प्लान करें और हर लुक को अपनाएं।",
        "input_label": "एक विषय दर्ज करें...",
        "generate_btn": "जादू उत्पन्न करें ✨",
        "login_title": "अपने स्टाइल हब में लॉग इन करें",
        "signup_title": "फैशन समुदाय में शामिल हों",
    }
}

# --- App Logic ---

# Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = None
if "language" not in st.session_state:
    st.session_state.language = "English"

# --- Sidebar ---
with st.sidebar:
    st.title("StyleSense 👗")
    
    # Language Selector
    st.session_state.language = st.selectbox("Language / भाषा / Idioma", list(LANGUAGES.keys()))
    
    if st.session_state.authenticated:
        st.write(f"Hello, *{st.session_state.username}*! 💖")
        menu = st.radio("Navigation", ["Home", "Social Media Content", "Occasion Styling", "Daily Planner", "Style Quiz"])
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.username = None
            st.rerun()
    else:
        menu = "Login"

# --- Main Content ---

txt = LANGUAGES[st.session_state.language]

if menu == "Login":
    st.title(txt["welcome"])
    st.markdown(f"*{txt['home_desc']}*")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader(txt["login_title"])
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            if authenticate_user(login_user, login_pass):
                st.session_state.authenticated = True
                st.session_state.username = login_user
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid Username or Password")
                
    with tab2:
        st.subheader(txt["signup_title"])
        new_user = st.text_input("New Username", key="new_user")
        new_pass = st.text_input("New Password", type="password", key="new_pass")
        if st.button("Sign Up"):
            success, msg = register_user(new_user, new_pass)
            if success:
                st.success(msg)
            else:
                st.error(msg)

elif menu == "Home":
    st.title(f"{txt['welcome']} ✨")
    st.image("https://images.unsplash.com/photo-1490481651871-ab68de25d43d?q=80&w=2070&auto=format&fit=crop", width="stretch")
    st.markdown("""
    ### Features of StyleSense:
    - **Occasion-Based Styling**: Get the perfect look for any event.
    - **Daily Outfit Planner**: Wake up and know exactly what to wear.
    - **Social Media Magic**: Create captions and posts instantly.
    - **Style Quiz**: Discover your unique fashion personality.
    """)

elif menu == "Social Media Content":
    st.header("📱 Social Media Content Generator")
    st.write("Generate engaging content for your fashion posts!")
    
    topic = st.text_input("Enter a topic (e.g., 'Summer Beach Party', 'Vintage Denim')")
    platform = st.multiselect("Select Platforms", ["Instagram", "Twitter", "WhatsApp"])
    
    if st.button(txt["generate_btn"]):
        if topic and platform:
            with st.spinner("Generating creative content..."):
                prompt = f"Generate clear, creative, and engaging social media content for the following fashion topic: '{topic}'. \n\n"
                for p in platform:
                    prompt += f"- For {p}: Create a post/caption appropriate for this platform.\n"
                
                result = generate_content(prompt)
                st.subheader("Your Content:")
                st.success("Generated Successfully!")
                st.markdown(result)
        else:
            st.warning("Please enter a topic and select at least one platform.")

elif menu == "Occasion Styling":
    st.header("👗 Occasion-Based Styling")
    st.write("What's the occasion today?")
    
    occasion = st.selectbox("Select Occasion", ["Party", "College", "Office", "Wedding", "Date Night", "Casual Outing"])
    preferences = st.text_area("Any specific preferences? (e.g., 'Prefer comfortable shoes', 'No bright colors')")
    
    if st.button("Get Styling Advice"):
        with st.spinner("Curating your look..."):
            prompt = f"Suggest a complete outfit for a '{occasion}'. \nUser Preferences: {preferences}. \nProvide:\n1. Top/Dress\n2. Bottoms\n3. Footwear\n4. Accessories\n5. Makeup/Hair tip.\nMake it stylish and cohesive."
            result = generate_content(prompt)
            st.markdown(result)

elif menu == "Daily Outfit Planner":
    st.header("📅 Daily Outfit Planner")
    
    day = datetime.datetime.now().strftime("%A")
    st.write(f"Today is **{day}**.")
    
    weather = st.selectbox("How's the weather?", ["Sunny", "Rainy", "Cold", "Windy", "Pleasant"])
    mood = st.selectbox("What's your mood?", ["Energetic", "Lazy", "Professional", "Romantic", "Bold"])
    
    if st.button("Plan My Outfit"):
        with st.spinner("Planning your day..."):
            prompt = f"Suggest a daily outfit for a {day}. Weather: {weather}. User Mood: {mood}. content needs to be short and concise."
            result = generate_content(prompt)
            st.info(result)

elif menu == "Style Quiz":
    st.header("🧩 Style Personality Quiz")
    st.write("Answer a few questions to find your style archetype!")
    
    q1 = st.radio("Choose a color palette:", ["Neutrals (Black, White, Beige)", "Pastels (Pink, Mint, Lavender)", "Bold & Bright (Red, Yellow, Blue)", "Earth Tones (Green, Brown, Rust)"])
    q2 = st.radio("Pick a footwear style:", ["Sneakers", "Heels", "Boots", "Loafers/Flats"])
    q3 = st.radio("Your ideal weekend outfit:", ["Hoodie & Sweatpants", "Floral Dress", "Blazer & Jeans", "Leather Jacket & Tee"])
    
    if st.button("Analyze My Style"):
        with st.spinner("Analyzing..."):
            prompt = f"Based on these choices, define the user's fashion style personality:\n1. Color Palette: {q1}\n2. Footwear: {q2}\n3. Weekend Outfit: {q3}.\nGive them a Style Persona Name (e.g., 'Chic Minimalist') and a brief description."
            result = generate_content(prompt)
            st.balloons()
            st.success("Your Style Persona:")
            st.markdown(result)

# --- Footer ---
st.markdown("---")
st.markdown("Created with ❤️ by **StyleSense AI**")

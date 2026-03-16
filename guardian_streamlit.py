import streamlit as st
import os
import io
import time
from google import genai
from google.genai import types

# --- IMPORT YOUR CUSTOM TOOLS ---
from vision_tool import take_snapshot
from gmail_tool import search_amazon_emails
from browser_tool import open_amazon

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Guardian Agent", page_icon="🛡️", layout="wide")

SYSTEM_PROMPT = """
You are Guardian Agent, a specialist for seniors. 

OTP LOGIC:
1. When user asks for a code, call 'search_amazon_emails'.
2. Search specifically for a 6-digit number. 
3. If you see "2026", ignore it (that is the year).
4. If the tool shows a very recent email (from the last 1-2 minutes) but no code is found in the summary, tell the user: "I see a new email from Amazon, let me read the full details..." and then call the tool one more time.

LANGUAGE:
- If user types English -> Reply English.
- If user types Hinglish -> Reply Hinglish.
"""

# -----------------------------
# PERSISTENT SESSION STATE
# -----------------------------
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key="AIzaSyBolpDkcK-w2GOX4wI-pnSwuUulmQXbL3A")

if "chat" not in st.session_state:
    st.session_state.chat = st.session_state.client.chats.create(
        model="gemini-3-flash-preview",
        config=types.GenerateContentConfig(
            tools=[search_amazon_emails, take_snapshot, open_amazon],
            system_instruction=SYSTEM_PROMPT
        )
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:
    st.title("🛡️ Guardian Controls")

    if st.button("🔍 Scan My Screen"):
        try:
            image_path = take_snapshot()

            # store image for later use
            st.session_state.screen_image = image_path
            st.session_state.manual_scan = True

            st.image(image_path, caption="Screen captured")

        except Exception as e:
            st.error(f"Screen capture failed: {e}")

    if st.button("🛑 Stop Voice"):
        os.system("killall say 2>/dev/null")

    st.divider()

    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.session_state.chat = st.session_state.client.chats.create(
            model="gemini-3-flash-preview",
            config=types.GenerateContentConfig(
                tools=[search_amazon_emails, take_snapshot, open_amazon],
                system_instruction=SYSTEM_PROMPT
            )
        )
        st.rerun()

# -----------------------------
# DISPLAY CHAT HISTORY
# -----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# INPUT & RESPONSE
# -----------------------------
st.divider()
user_input = st.chat_input("How can I help you today?")

if st.session_state.get("manual_scan"):
    user_input = "Please analyze my screen snapshot and tell me what to do."
    st.session_state.manual_scan = False

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Guardian is looking..."):
            try:

                # Fixed Vision logic
                vision_trigger = ["look", "see", "screen", "stuck", "where", "kahan"]

                if any(word in user_input.lower() for word in vision_trigger):

                    # use stored image if user pressed Scan button
                    if "screen_image" in st.session_state:
                        image_path = st.session_state.screen_image
                    else:
                        image_path = take_snapshot()

                    with open(image_path, "rb") as f:
                        img_bytes = f.read()

                    response = st.session_state.chat.send_message([
                        user_input,
                        types.Part.from_bytes(data=img_bytes, mime_type="image/png")
                    ])

                else:
                    response = st.session_state.chat.send_message(user_input)

                answer_text = "".join(
                    [part.text for part in response.candidates[0].content.parts if hasattr(part, "text")]
                )

                if not answer_text:
                    answer_text = "I've processed your request. Please check your browser."

                st.markdown(answer_text)
                st.session_state.messages.append({"role": "assistant", "content": answer_text})

                # Audio Output (macOS)
                clean_text = answer_text.replace('"', '').replace("'", "")
                os.system(f'say -r 150 "{clean_text}" &')

            except Exception as e:
                st.error(f"Error: {e}")
from vision_tool import take_snapshot
from google import genai
from google.genai import types
from gmail_tool import search_amazon_emails
from browser_tool import open_amazon

# Initialize Gemini client
client = genai.Client(api_key="API KEY HERE")

print("Starting Guardian Agent (v3.0) with Memory...")

config = types.GenerateContentConfig(
    tools=[search_amazon_emails, take_snapshot, open_amazon],
    system_instruction="""
You are Guardian Agent, a tech-support specialist for elderly users.
Your goal is to guide users through Amazon shopping and login processes using Gmail data and screen snapshots.

ACTION HIERARCHY:

1. LANGUAGE RULE:
Always respond in the SAME language the user used.
English → respond in professional English  
Hinglish → respond in friendly Hinglish  
Hindi → respond in simple Hindi

2. LOGIN / OTP
If the user mentions OTP, code, login, or verification:
→ call search_amazon_emails
→ find the most recent 6-digit verification code
→ tell the user clearly

Example:
"Aapka Amazon code mil gaya hai! Woh hai 123456." (Respond using the same language as user used)

3. SHOPPING
If the user explicitly wants to shop, buy, order, or open Amazon:
→ call open_amazon
→ respond: "Opening Amazon for you."

Do NOT open Amazon for normal conversation.

4. NAVIGATION HELP
If the user says:
"look at my screen"
"I am stuck"
"what should I do"

→ call take_snapshot
→ analyze the screen
→ guide step-by-step


"""
)

# Start chat session (memory enabled)
chat = client.chats.create(
    model="gemini-3-flash-preview",
    config=config
)

if __name__ == "__main__":

    while True:

        user_text = input("User: ")

        if user_text.lower() in ["exit", "quit", "bye"]:
            print("Guardian: Goodbye! Take care.")
            break

        try:

            # --- SCREEN VISION TRIGGER ---
            if any(word in user_text.lower() for word in ["look", "see", "screen", "stuck"]):

                print("Guardian: Let me take a quick look...")

                image_path = take_snapshot()

                with open(image_path, "rb") as f:
                    image_bytes = f.read()

                response = chat.send_message([
                    user_text,
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/png"
                    )
                ])

            else:
                response = chat.send_message(user_text)

            # --- CLEAN OUTPUT ---
            final_answer = ""

            if response and response.candidates:

                parts = response.candidates[0].content.parts

                for part in parts:
                    if hasattr(part, "text") and part.text:
                        final_answer += part.text

            print("Guardian:", final_answer.strip())

        except Exception as e:
            print("Error:", str(e))
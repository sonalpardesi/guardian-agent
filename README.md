# 🛡️ Guardian Agent: Agent for non techies

Guardian Agent is a specialized AI assistant built to help non tech users navigate digital hurdles—specifically online shopping and secure logins, password resets etc. By combining **Gemini 3 Flash** with real-time browser and email tools, it acts as a patient, multilingual "digital companion" for those who find modern tech-support overwhelming.

## 📍 Localized for India
The agent is optimized for **Amazon.in**, ensuring local users get relevant shopping results and troubleshooting help tailored to their region. Agent speaks in English, hindi and hinglish.

## 📺 Demo & Submission Links
- **Video Demo:** https://youtu.be/_KB_X5uT9-U


## 🛠️ Tech Stack (Google Cloud Services Used)

- **Core Model**: Gemini 3 Flash (via the Google Gen AI Python SDK).
- **Authentication**: OAuth 2.0 (for secure Gmail access).
- **Tools & APIs**:
- **Gmail API**: For automated, regex-based OTP extraction.
- **Gemini Multimodal Reasoning**: For real-time UI/UX screenshot analysis.
- **Python Backend**: Orchestrates the AI agent and tool execution.
- **Frontend**: Streamlit (deployed as a responsive web interface).
- **Output**: Native macOS say synthesis for Voice-Guided Accessibility.

## 📁 Proof of Google Cloud Services Usage

- 1. Screenshots showing Google Cloud setup and API usage are included in:

/proof_of_deployment

These include:
- Google Cloud project dashboard
- Gmail API enabled
- OAuth client configuration
- Gmail API overview 

- 2. **Code Implementation:** - See `gmail_tool.py` for direct Gmail API integration.
   - See `guardian.py` for the Gemini 3 Flash model configuration and system instructions.


## ⚙️ How to Run


- 1. Clone the repository.

- 2. Install dependencies:

pip install -r requirements.txt

- 3. Set your Gemini API key:

export GEMINI_API_KEY=YOUR_API_KEY

- 4. Run the application:

streamlit run guardian_streamlit.py

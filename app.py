import streamlit as st
import google.generativeai as genai
import re
import logging
import os
from dotenv import load_dotenv

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

st.set_page_config(
    page_title="AutoMail",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Gemini API Setup ---
@st.cache_resource
def configure_gemini():
    """
    Configures the Gemini API with the key from Streamlit secrets.
    Handles potential errors if the API key is missing.
    """
    load_dotenv() 
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            st.error("Gemini API key not found. Please add it to your .env file.")
            st.stop()
        genai.configure(api_key=api_key)
        logging.info("Gemini API configured successfully.")
    except Exception as e:
        st.error(f"Failed to configure Gemini API: {e}")
        logging.error(f"Gemini configuration error: {e}")
        st.stop()

configure_gemini()

# --- Preprocessing Engine ---
def clean_email_text(text):
    """
    Cleans email text by removing common signatures, disclaimers, greetings,
    and excessive whitespace.

    Args:
        text (str): The raw email body text.

    Returns:
        str: The cleaned email body text.
    """
    # Remove signatures and common closing phrases
    text = re.sub(r'(?i)(best regards|sincerely|cheers|thanks|regards|yours truly|cordially)[\s\S]*', '', text)
    # Remove "Sent from my..." lines
    text = re.sub(r'Sent from my .*', '', text, flags=re.IGNORECASE)
    # Remove unsubscribe links and confidentiality notices
    text = re.sub(r'unsubscribe from this list.*', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'confidentiality notice.*', '', text, flags=re.IGNORECASE | re.DOTALL)
    # Remove common greetings
    text = re.sub(r'^(Hi|Hello|Dear)[\s\S]*?,', '', text, flags=re.IGNORECASE)
    # Remove excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

# --- Core Engines ---
def get_gemini_response(prompt, model_name="gemini-2.5-flash"):
    """
    Calls the Gemini API to get a response for a given prompt.

    Args:
        prompt (str): The prompt to send to the model.
        model_name (str): The name of the Gemini model to use.

    Returns:
        str: The generated text response, or an error message.
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        logging.error(f"Error calling Gemini API: {e}")
        st.error(f"An error occurred while communicating with the Gemini API: {e}")
        return None

def summarize_email(subject, body, level):
    """

    Generates a summary for an email using the Gemini API.

    Args:
        subject (str): The email subject.
        body (str): The cleaned email body.
        level (str): The desired summary level ('Short', 'Medium', 'Long').

    Returns:
        str: The generated summary.
    """
    level_instruction = {
        'Short (1-2 sentences)': "in one to two concise sentences",
        'Medium (bullet points)': "as a series of key bullet points",
        'Long (paragraph)': "in a detailed paragraph"
    }
    prompt = f"""
    Summarize the following email {level_instruction[level]}.

    **Subject:** {subject}

    **Body:**
    {body}

    **Summary:**
    """
    return get_gemini_response(prompt)

def generate_response(subject, body, summary, tone):
    """
    Generates a draft response to an email based on its content and summary.

    Args:
        subject (str): The original email subject.
        body (str): The original email body.
        summary (str): The summary of the email.
        tone (str): The desired tone for the response.

    Returns:
        str: The generated draft response.
    """
    prompt = f"""
    Based on the following email and its summary, generate a context-aware draft response with a **{tone}** tone.
    The response should be personalized and ready to be sent. Do not include a subject line.

    **Original Email Subject:** {subject}
    **Original Email Body:**
    {body}

    **Summary of Email:**
    {summary}

    **Draft Response:**
    """
    return get_gemini_response(prompt)

# --- User Interaction Interface ---
st.title("AutoMail 📧")
st.markdown("Paste an email below to get a quick summary and a suggested reply. This tool helps you manage your inbox faster!")

# Initialize session state for storing results
if 'summary' not in st.session_state:
    st.session_state.summary = ""
if 'response' not in st.session_state:
    st.session_state.response = ""

with st.sidebar:
    st.header("⚙️ Settings")
    summary_level = st.selectbox(
        "Choose Summary Level",
        ('Short (1-2 sentences)', 'Medium (bullet points)', 'Long (paragraph)'),
        help="Select how detailed you want the summary to be."
    )
    response_tone = st.selectbox(
        "Choose Response Tone",
        ('Professional', 'Casual', 'Direct', 'Friendly', 'Customer Service'),
        help="Select the tone for the generated email response."
    )

st.header("✉️ 1. Input Email")
email_subject = st.text_input("Subject", placeholder="Enter the email subject here")
email_body = st.text_area("Body", placeholder="Paste the full email body here", height=250)

if st.button("✨ Generate Summary & Response", type="primary"):
    if not email_subject or not email_body:
        st.warning("Please provide both an email subject and body.")
    else:
        with st.spinner("Analyzing email and crafting response..."):
            # Step 1: Preprocessing
            cleaned_body = clean_email_text(email_body)

            # Step 2: Summarization
            summary = summarize_email(email_subject, cleaned_body, summary_level)
            st.session_state.summary = summary if summary else "Could not generate summary."

            # Step 3: Response Generation
            if summary:
                response = generate_response(email_subject, cleaned_body, summary, response_tone)
                st.session_state.response = response if response else "Could not generate response."
            else:
                st.session_state.response = "Could not generate a response without a summary."
        st.success("Analysis complete!")


# --- Output and Feedback ---
if st.session_state.summary or st.session_state.response:
    st.header("📊 2. Results")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📋 Summary")
        st.markdown(st.session_state.summary)

    with col2:
        st.subheader("✍️ Suggested Response")
        edited_response = st.text_area(
            "You can edit the response here before using it:",
            value=st.session_state.response,
            height=200
        )

        # Simple feedback mechanism
        st.write("Was this response helpful?")
        feedback_col1, feedback_col2, _ = st.columns([1, 1, 5])
        if feedback_col1.button("👍 Yes"):
            st.toast("Thanks for your feedback!", icon="😊")
            logging.info(f"Positive feedback received for response: {edited_response}")

        if feedback_col2.button("👎 No"):
            st.toast("Sorry to hear that. Your feedback helps us improve!", icon="😕")
            logging.info(f"Negative feedback received for response: {edited_response}")
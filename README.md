AutoMail

AutoMail is a web application built with Streamlit that leverages the power of the Google Gemini API to help you manage your inbox more efficiently. It can summarize long emails and generate context-aware, personalized draft responses in various tones.


Features

Intelligent Preprocessing: Automatically cleans email text by removing signatures, disclaimers, and irrelevant metadata.

Customizable Summaries: Generates summaries at different levels of detail:

Short: 1-2 concise sentences.

Medium: Key bullet points.

Long: A detailed paragraph.

AI-Powered Response Generation: Drafts context-aware replies based on the email's content.

Tone Adjustment: Allows you to set the tone of the generated response (e.g., Professional, Casual, Friendly).

Interactive UI: A simple, user-friendly interface to input emails and view the results side-by-side.

Model Debugging: Includes a utility to list available Gemini models your API key can access.


Setup and Installation

Follow these steps to get the application running on your local machine.

1. Clone the Repository

git clone <your-repository-url>
cd <your-repository-directory>

2. Create and Activate a Virtual Environment

It's highly recommended to use a virtual environment to manage project dependencies.

Windows:

python -m venv venv
.\venv\Scripts\activate

macOS / Linux:

python3 -m venv venv
source venv/bin/activate

3. Install Dependencies

Install all the required Python packages using the requirements.txt file.

pip install -r requirements.txt

4. Set Up Environment Variables

The application requires a Google Gemini API key to function.

Create a file named .env in the root of the project directory.

Add your API key to this file as shown below:

GEMINI_API_KEY="YOUR_API_KEY_HERE"

You can get a key from Google AI Studio.


How to Run the Application 

Once the setup is complete, you can run the Streamlit application with the following command:

streamlit run email_assistant_app.py


Your default web browser will open a new tab with the running application. Now you can paste an email subject and body, choose your settings in the sidebar, and click "Generate Summary & Response" to see the magic happen!
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config.settings import GEMINI_API_KEY


llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", api_key=GEMINI_API_KEY)


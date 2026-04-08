import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# We will use gemini-1.5-pro or gemini-2.0-flash depending on environment
# Fallback to standard names if not given
model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash") # Use flash for speed, or pro for thinking

# Initialize LLM
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Warning: GOOGLE_API_KEY not set in .env. Continuing with mock agent.")
    llm = None
else:
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.7,
            google_api_key=api_key
        )
    except Exception as e:
        print(f"Warning: LLM Initialization failed. Continuing with mock. {e}")
        llm = None

def generate_outreach_strategy(customer_data, churn_risk):
    """
    Given customer metrics and churn risk, generates a strategy and personalized email.
    """
    if llm is None:
        return {
            "strategy": "Requires GenAI execution",
            "subject": "Missing API Key",
            "body": "Please add GOOGLE_API_KEY to your .env file to enable the LangChain Agent.",
            "recommended_action": "Email"
        }
        
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert Customer Success AI Manager. Your goal is to review customer usage data, determine the best strategy to retain them, and write a personalized email."),
        ("user", "Customer Name: {name}\n"
                 "Churn Probability: {churn_risk}%\n"
                 "Login Days Last 30 Days: {login_days}\n"
                 "Session Duration Avg (mins): {session_duration}\n"
                 "Support Tickets Opened: {support_tickets}\n"
                 "Feature Adoption Score (0-100): {adoption_score}\n"
                 "Days Since Last Login: {days_since}\n\n"
                 "Based on this data, provide a JSON response EXACTLY in this format, with no markdown code blocks outside of the JSON:\n"
                 "{{\n"
                 '  "strategy": "Brief explanation of why you chose the particular action",\n'
                 '  "recommended_action": "Discount / Support Call / Feature Tutorial / Check-in",\n'
                 '  "subject": "Email Subject Line",\n'
                 '  "body": "Full Email Body text. Use placeholders like [Your Name] if needed."\n'
                 "}}")
    ])
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({
            "name": customer_data.get("name", "Customer"),
            "churn_risk": round(churn_risk * 100, 1),
            "login_days": customer_data.get("login_days_last_30", 0),
            "session_duration": customer_data.get("avg_session_duration_mins", 0),
            "support_tickets": customer_data.get("support_tickets_opened", 0),
            "adoption_score": customer_data.get("feature_adoption_score", 0),
            "days_since": customer_data.get("days_since_last_login", 0)
        })
        
        # Super simple JSON parsing
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
            
        result = json.loads(content)
        return result
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return {
            "strategy": "Fallback static strategy due to LLM error.",
            "recommended_action": "General Check-in",
            "subject": "Checking in on your experience",
            "body": "Hi there,\n\nWe noticed it's been a while since your last visit. We're here to help if you have any questions.\n\nBest,\nPredictive Customer Success Team"
        }

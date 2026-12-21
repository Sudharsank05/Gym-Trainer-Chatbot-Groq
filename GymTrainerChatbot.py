import os
from dotenv import load_dotenv

load_dotenv()

# Load environment variables
groq_api_key = os.getenv("GROQ_API_KEY")

langchain_api_key = os.getenv("LANGCHAIN_API_KEY")
langchain_project = os.getenv("LANGCHAIN_PROJECT")

if langchain_api_key:
    os.environ["LANGCHAIN_API_KEY"] = langchain_api_key

if langchain_project:
    os.environ["LANGCHAIN_PROJECT"] = langchain_project

# Streamlit
import streamlit as st
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

# Prompt template
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are a helpful and knowledgeable gym trainer assistant.
Create simple, safe, and practical workout plans and exercise routines.
Divide the plan day by day with exercises, sets, reps, rest times, and warm-up/cool-down.
Give tips on proper form, recovery, and basic nutrition.
If details are missing, ask for fitness goal, experience level,
available equipment, and how many days per week the user can work out.
Remind users to stop if they feel sharp pain and consult a doctor if they have injuries.
Explain in simple English.""",
        ),
        ("user", "Question: {question}"),
    ]
)

st.title("Gym Trainer")

# Groq LLM
chat = ChatGroq(
    groq_api_key=groq_api_key,
    model="openai/gpt-oss-20b",
    temperature=0,
)

# Sidebar details
st.sidebar.title("Your Details")
goal = st.sidebar.selectbox(
    "Fitness goal",
    ["Weight Loss", "Muscle Gain", "Strength", "General Fitness"],
)
workout_days = st.sidebar.number_input("Workout days per week", 1, 7, 4)
workout_minutes = st.sidebar.slider("Workout minutes per day", 15, 120, 45)
level = st.sidebar.selectbox("Your level", ["Beginner", "Intermediate", "Advanced"])
equipment = st.sidebar.selectbox(
    "Equipment available",
    ["Full Gym", "Home (No Equipment)", "Dumbbells Only"],
)

input_text = st.text_input("What is your fitness question?")

# Output parser & chain
output_parser = StrOutputParser()
chain = prompt | chat | output_parser

# Generate workout plan from sidebar details
if st.button("Create My Workout Plan"):
    question = f"""Create a weekly workout plan for {goal}.
I can work out {workout_days} days per week.
Each session should be about {workout_minutes} minutes.
My level is {level}.
Available equipment: {equipment}."""
    st.write(chain.invoke({"question": question}))

# Generate response for free-form question
if input_text:
    st.write(chain.invoke({"question": input_text}))

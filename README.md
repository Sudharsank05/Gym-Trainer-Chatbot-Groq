# Gym Trainer Chatbot (Groq + LangChain + Streamlit)

A lightweight, interactive AI fitness assistant built with **Streamlit**, **LangChain (LCEL)**, and **Groq** (`openai/gpt-oss-20b`). It generates structured, day-by-day workout plans from user preferences in the sidebar and answers free-form fitness questions in plain English.

---

## Features

- **Structured Workout Plan Generator**: Select your fitness goal, weekly schedule, session duration, experience level, and available equipment in the sidebar, then click **Create My Workout Plan**.
- **Free-Form Fitness Q&A**: Ask general workout, exercise form, recovery, or nutrition questions through the main text input.
- **Prompted Safety & Clarity Guardrails**:
  - Organizes plans day by day with exercises, sets, reps, rest intervals, warm-up, and cool-down.
  - Includes tips on form, recovery, and basic nutrition.
  - Prompts for missing details (goal, experience level, equipment, days per week) when a question is underspecified.
  - Reminds users to stop on sharp pain and consult a doctor for injuries.
  - Uses `temperature=0` for consistent, repeatable responses in simple English.
- **Environment-Based Configuration**: Loads API keys securely from a local `.env` file via `python-dotenv` (excluded from Git via `.gitignore`).

---

## Architecture

The application follows a minimal **LangChain Expression Language (LCEL)** pipeline wired directly into a Streamlit interface:

```mermaid
flowchart LR
    A["Streamlit UI<br/>(Sidebar Form or Text Input)"] --> B["ChatPromptTemplate<br/>(System Rules + User Question)"]
    B --> C["ChatGroq<br/>(openai/gpt-oss-20b, temp=0)"]
    C --> D["StrOutputParser"]
    D --> E["Streamlit Output<br/>(st.write)"]
```

### How It Works

1. **Configuration (`python-dotenv`)**: Reads `GROQ_API_KEY` and optional LangSmith variables (`LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`) from `.env` at startup.
2. **Prompt Design (`ChatPromptTemplate`)**: Separates the trainer persona, formatting structure, and safety reminders into a system message while injecting user queries via `{question}`.
3. **LLM Inference (`ChatGroq`)**: Calls Groq's hosted `openai/gpt-oss-20b` model with `temperature=0` to favor predictable, structured plans over creative variation.
4. **Output Parsing (`StrOutputParser`)**: Converts the model message into plain text/Markdown for rendering with `st.write`.
5. **Two Entry Points in the UI**:
   - **Sidebar form**: Combines five inputs into a structured prompt string when **Create My Workout Plan** is clicked.
   - **Text input**: Sends any free-form fitness question directly to the same reusable `chain`.

---

## Tech Stack

| Component | Technology | Purpose |
| --- | --- | --- |
| UI Framework | [Streamlit](https://streamlit.io/) | Interactive sidebar controls, text input, and output rendering |
| LLM Orchestration | `langchain-core` (LCEL) | Prompt templating, chain composition, and output parsing |
| LLM Provider | `langchain-groq` (`ChatGroq`) | Fast inference on `openai/gpt-oss-20b` |
| Config Management | `python-dotenv` | Loads local API credentials from `.env` |
| Language | Python 3.x | Application runtime |

---

## Project Structure

```text
Gym-Trainer-Chatbot-Groq/
├── GymTrainerChatbot.py   # Streamlit UI, prompt template, Groq LLM, and LCEL chain
├── .gitignore             # Excludes .env, venv/, __pycache__/, and *.py[cod]
└── README.md              # Project documentation
```

---

## Getting Started

### Prerequisites

- Python 3.x
- A [Groq API key](https://console.groq.com/)

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/Sudharsank05/Gym-Trainer-Chatbot-Groq.git
   cd Gym-Trainer-Chatbot-Groq
   ```

2. **Create and activate a virtual environment**

   ```bash
   python3 -m venv venv
   source venv/bin/activate      # macOS / Linux
   # venv\Scripts\activate       # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install streamlit langchain-core langchain-groq python-dotenv
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root:

   ```env
   GROQ_API_KEY=your_groq_api_key_here

   # Optional: LangSmith observability
   # LANGCHAIN_API_KEY=your_langchain_api_key_here
   # LANGCHAIN_PROJECT=your_project_name
   # LANGCHAIN_TRACING_V2=true
   ```

   > **Note:** The app forwards `LANGCHAIN_API_KEY` and `LANGCHAIN_PROJECT` into `os.environ` when present, but does not set `LANGCHAIN_TRACING_V2` automatically. Include `LANGCHAIN_TRACING_V2=true` in `.env` if you want to enable LangSmith tracing.

### Run the App

```bash
streamlit run GymTrainerChatbot.py
```

Open the local URL displayed in the terminal (by default `http://localhost:8501`).

---

## Usage Examples

### 1. Generate a Personalized Weekly Plan

Configure the sidebar inputs:

- **Fitness goal**: `Weight Loss`, `Muscle Gain`, `Strength`, or `General Fitness`
- **Workout days per week**: `1` to `7` (default: `4`)
- **Workout minutes per day**: `15` to `120` (default: `45`)
- **Your level**: `Beginner`, `Intermediate`, or `Advanced`
- **Equipment available**: `Full Gym`, `Home (No Equipment)`, or `Dumbbells Only`

Click **Create My Workout Plan** to receive a day-by-day routine tailored to those inputs.

### 2. Ask a Free-Form Question

Enter a question in **What is your fitness question?**, for example:

- *"What is a good 10-minute warm-up before leg day?"*
- *"How can I improve my push-up form as a beginner?"*
- *"What should I eat after an evening strength workout?"*

---

## Key Engineering Highlights

- **Composable LCEL Pipeline**: Uses `prompt | chat | output_parser` to keep prompt formatting, model invocation, and parsing decoupled and easy to swap (e.g., replacing the model or adding structured output).
- **Deterministic Generation**: Sets `temperature=0` so workout plans stay focused, repeatable, and aligned with user constraints.
- **Safety-First System Prompt**: Encodes missing-input handling and injury/pain disclaimers directly at the prompt layer.
- **Clean Secret Handling**: Keeps credentials out of source control via `.env` and `.gitignore`.

---

## Current Limitations & Planned Improvements

This project is an intentionally compact MVP. Natural next steps for production readiness include:

- **Conversation Memory**: Maintain multi-turn history using `st.session_state` so users can request follow-up edits to a generated plan.
- **Error Handling & UX Feedback**: Validate `GROQ_API_KEY` at startup, wrap API calls in `try`/`except`, and add loading indicators (`st.spinner`).
- **Avoid Duplicate Reruns**: Gate the free-form query behind a form/submit action so Streamlit reruns do not re-invoke the LLM unnecessarily when clicking the sidebar button.
- **Streaming Responses**: Use `chain.stream(...)` with `st.write_stream(...)` for faster perceived latency.
- **Dependency Pinning & Tests**: Add a `requirements.txt` (or `pyproject.toml`) and unit tests for prompt construction and chain wiring.
- **Observability Toggle**: Document or explicitly configure `LANGCHAIN_TRACING_V2` when using LangSmith.

---

## Disclaimer

This application generates AI-assisted general fitness information and is **not** a substitute for medical advice or guidance from a certified personal trainer. Stop immediately if you experience sharp pain and consult a healthcare professional if you have injuries or medical conditions.

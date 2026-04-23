# Ela

## Description
Ela (Enhanced Learning Assistant) is a beautiful, terminal-based AI engineer and companion powered by the Anthropic Claude 3 Sonnet AI. Designed for a premium chat experience, it provides an interactive command-line interface with seamless Markdown support. Ela acts as your personal AI assistant, maintaining conversation history to deliver intelligent, context-aware responses seamlessly within your terminal.

## Setup
Follow these steps to set up and run Ela locally:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/Ela.git
   cd Ela
   ```

2. **Create and activate a virtual environment (Optional but Recommended):**
   - **Windows:**
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   Create a `.env` file in the root directory and add your Anthropic API key:
   ```env
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

5. **Run the Project:**
   You can start the assistant by running either `main.py` or `ela.py`:
   ```bash
   python main.py
   # OR
   python ela.py
   ```

## Features
- **Continuous AI Chat:** Maintains an active conversation history for intelligent, context-aware interactions.
- **Claude 3 Sonnet Power:** Integrates with Anthropic's advanced language model for highly accurate, state-of-the-art responses.
- **Rich Terminal UI:** Utilizes the `rich` library to render a visually appealing, user-friendly CLI with full Markdown syntax highlighting.
- **Environment Management:** Uses `.env` via `dotenv` for secure and robust configuration management.
- **Graceful Error Handling:** Safely manages API errors, authentication issues, and user interruptions (such as `Ctrl+C`).
- **Flexible Entry Points:** Offers multiple tailored entry points including `main.py` for an extensive engineered environment and `ela.py` as a straightforward standalone assistant loop.
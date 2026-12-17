# Multi-Agent Research Paper & Experiment Planner

An interactive **multi-agent AI application** built with **LangGraph**, **Google Gemini**, and **Streamlit** that automates the early stages of academic research. Given a research topic, the system retrieves relevant papers from ArXiv, analyzes existing literature to uncover research gaps, designs a structured experiment plan, and pauses for **human-in-the-loop review** so you can iteratively refine the plan before exporting the final output.

🚀 **Live Demo:** [Open Multi-Agent Research & Experiment Planner](https://multi-agent-research-planner-dp2pj2gg3yevhbhnebge7m.streamlit.app/)

> **API Key Info:** Enter your own Gemini API key in the left sidebar when running the live app. Your key is used only for your active session and is not stored.

---

## Key Features

- **Automated Literature Retrieval**: Queries the ArXiv API directly based on your topic and requested paper count, fetching paper titles, authors, summaries, and links.
- **SSL-Safe API Calls**: Uses `certifi` certificates to prevent common Windows/corporate SSL verification errors while connecting to ArXiv.
- **Research Gap Analysis**: Synthesizes retrieved abstracts using Gemini to pinpoint open challenges, methodological limitations, dataset constraints, and underexplored directions.
- **Structured Experiment Design**: Generates a step-by-step experimental plan (objectives, methodology, datasets, baselines, evaluation metrics, and expected outcomes) grounded in the identified gaps.
- **Human-in-the-Loop (HITL) Feedback Loop**: Uses LangGraph's checkpointing and interrupt/resume workflow to pause execution after drafting the plan—allowing you to either request targeted revisions or approve the final output.
- **Clean Export**: Supports exporting the finalized research findings and experiment plan as downloadable Markdown (`.md`) files.

---

## Architecture & Workflow

The application is orchestrated as a stateful graph in LangGraph (`graph.py`). Each node reads from and updates a shared state (`state.py`) as it moves through the pipeline:

```mermaid
flowchart LR
    A[User Input<br/>Topic & Max Papers] --> B[searcher<br/>ArXiv API + certifi]
    B --> C[gap_finder<br/>Gemini Analysis]
    C --> D[experiment_designer<br/>Gemini Planning]
    D --> E{human_review<br/>Graph Interrupt}
    E -->|Request Revision + Feedback| D
    E -->|Approve Plan| F[Final Output &<br/>Markdown Export]
```

### How Each Node Works

1. **`searcher` (`tools.py` / `nodes.py`)**
   - Takes the user's research topic and maximum paper limit from the Streamlit UI.
   - Queries the ArXiv API and parses relevant metadata (titles, authors, abstracts, and publication details) into the shared graph state.

2. **`gap_finder` (`nodes.py`)**
   - Receives the collected paper abstracts and prompts the Gemini model to compare approaches, surface contradictions, and highlight unanswered questions or limitations across the literature.

3. **`experiment_designer` (`nodes.py`)**
   - Converts the identified research gaps into a concrete, actionable experiment blueprint.
   - If the user submits revision feedback during human review, this node re-runs with both the previous draft and the feedback to produce an updated plan.

4. **`human_review` (`graph.py` / `app.py`)**
   - Pauses the graph via LangGraph's interrupt mechanism and displays the draft plan inside Streamlit.
   - **Revise**: Your comments are appended to state and routed back to `experiment_designer`.
   - **Approve**: Completes the workflow and unlocks the final downloadable `.md` report.

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Orchestration** | LangGraph | Stateful multi-agent graph, checkpointing, and human-in-the-loop interrupts |
| **LLM** | LangChain Google GenAI (`gemini-3.5-flash-lite`) | Literature synthesis, gap discovery, and iterative experiment planning |
| **Frontend UI** | Streamlit | Interactive input controls, progress display, review loop, and `.md` export |
| **Data Source** | ArXiv API + `certifi` | Fetching recent academic papers reliably with SSL verification |
| **Config & Env** | Python `venv`, `python-dotenv` | Isolated dependencies and secure local API key loading |

---

## Project Structure

```text
multi-agent-research-planner/
├── .gitignore          # Excludes .env, venv/, __pycache__/, and local secrets
├── app.py              # Streamlit frontend, session state handling, and export UI
├── graph.py            # LangGraph StateGraph definition, edges, and interrupt flow
├── nodes.py            # Core agent node logic (searcher, gap_finder, experiment_designer)
├── requirements.txt    # Python dependencies required to run the app
├── state.py            # Shared TypedDict / state schema passed between nodes
└── tools.py            # ArXiv search helper and SSL/certifi utility functions
```

---

## Setup & Local Installation

### Prerequisites
- Python **3.10+** installed on your system
- A valid **Google Gemini API Key** (from Google AI Studio)

### Step-by-Step Guide

1. **Clone the repository**
   ```bash
   git clone [https://github.com/siddharthmishra83882-sudo/multi-agent-research-planner.git](https://github.com/siddharthmishra83882-sudo/multi-agent-research-planner.git)
   cd multi-agent-research-planner
   ```

2. **Create and activate a virtual environment**
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the root directory (already ignored by `.gitignore` so your key stays private):
   ```env
   GOOGLE_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```
   Streamlit will open the app locally in your browser (typically at `http://localhost:8501`).

---

## Usage Workflow

1. Enter a **research topic** (e.g., *"Battery degradation prediction in EVs using transformers"*) and select the **maximum number of ArXiv papers** to retrieve.
2. Start the workflow and review the fetched literature list along with the synthesized **research gaps**.
3. Inspect the generated **experiment plan** at the `human_review` checkpoint.
4. Provide feedback to iterate on specific sections (dataset choice, baseline models, metrics, or scope), or approve the plan when satisfied.
5. Download the finalized report as a Markdown (`.md`) file.

---

## Troubleshooting

- **SSL Certificate Error on Windows**: Ensure `certifi` is installed from `requirements.txt`. If you are behind a strict corporate/college proxy, check your network or proxy certificate settings.
- **Missing API Key Error**: Verify that `.env` exists in the project root folder and contains `GOOGLE_API_KEY=...` with no extra quotes or spaces.
- **Virtual Environment Not Activating (PowerShell)**: If PowerShell blocks script execution, run:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
  ```

---

## License

This project is open for educational and personal research use. Feel free to adapt or extend it for your own workflows.

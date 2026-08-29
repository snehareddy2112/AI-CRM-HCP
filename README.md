# AI CRM for Healthcare Professionals (HCP) 🩺🤖

An intelligent, AI-first Customer Relationship Management (CRM) application designed for pharmaceutical and medical sales representatives. Medical representatives can log HCP interactions in plain natural language, view and search past logs, update records, receive strategic follow-up recommendations, and draft personalized follow-up emails—all powered by a **LangGraph ReAct Agent**, **Groq LLM**, **PostgreSQL**, and a real-time synchronized **React + Redux** frontend.

---

## 🌟 Key Features

1. **AI-First Natural Language Interaction Logging**: Reps describe visits, calls, or meetings in unstructured plain English. The agent extracts all 9 essential clinical CRM fields and stores them directly in PostgreSQL.
2. **Comprehensive 9-Field Extraction**:
   - **HCP Name** (Doctor / Specialist name)
   - **Interaction Date** (Resolves relative dates like "today", "20th July", "next Friday" to ISO `YYYY-MM-DD`)
   - **Interaction Type** (In-person meeting, phone call, email/virtual, congress)
   - **Discussion Summary** (Clinical topics, inquiries, feedback)
   - **Sentiment** (Positive, Very Positive, Neutral, Hesitant, Negative)
   - **Products Discussed** (Therapeutics, dosages, drug names)
   - **Materials Shared** (Brochures, clinical trials, sample packs)
   - **Follow-up Date** (Scheduled next date)
   - **Next Action** (Agreed action items and next steps)
3. **AI Search & View**: Query past interactions by doctor name, therapeutic topic, or browse all recent logs.
4. **Natural Language Record Editing**: Modify existing logs simply by asking (e.g., *"Change interaction 1 sentiment to Positive and next action to schedule a demo"*).
5. **Strategic Follow-up Generation**: Context-aware, 3-tier follow-up action blueprints based on past meeting discussions.
6. **Automated Follow-up Email Drafting**: Generates professional, compliant emails with formatted Subject line and Body referencing meeting context.
7. **Real-Time Bidirectional Form Sync**: Any interaction created or updated by the AI assistant immediately populates and synchronizes the frontend Interaction Form via Redux.
8. **Manual Form Overrides**: Sales reps can directly edit fields in the form and click "Update Record" or "Save Record" with instant PostgreSQL persistence.

---

## 🏗️ Architecture & Data Flow

```
[ Medical Sales Rep ]
        │
        ▼ (Natural Language Chat / Manual Inputs)
[ React 19 + Redux Toolkit UI ]
        │
        ▼ (Axios HTTP POST /chat/ or REST CRUD)
[ FastAPI Backend Engine ]
        │
        ▼ (Agent Execution)
[ LangGraph ReAct Agent + Groq LLM ]
        │
        ├──► log_interaction       ──► [ PostgreSQL Database ]
        ├──► search_interactions    ──► [ PostgreSQL Database ]
        ├──► edit_interaction      ──► [ PostgreSQL Database ]
        ├──► suggest_followup      ──► [ LLM Generation ]
        └──► generate_email        ──► [ LLM Generation ]
        │
        ▼ (Structured JSON Response + Interaction Payload)
[ Redux State Store (interactionSlice / chatSlice) ]
        │
        ▼ (Real-Time State Binding)
[ Interaction Form & Chat Panel ]
```

---

## 🛠️ Tech Stack

| Layer | Technology | Description |
|---|---|---|
| **Frontend** | React 19, TypeScript, Vite | Modern, fast reactive user interface |
| **State Management** | Redux Toolkit (`@reduxjs/toolkit`, `react-redux`) | Centralized state with bidirectional synchronization |
| **Styling** | Vanilla CSS | Custom responsive design system with HSL colors & card elevation |
| **Backend Framework** | FastAPI, Uvicorn | High-performance asynchronous Python REST API |
| **Agent Framework** | LangGraph, LangChain Core | ReAct agent workflow and multi-tool orchestration |
| **LLM Provider** | Groq (`ChatGroq`) | Ultra-fast inference with tool calling support |
| **Database** | PostgreSQL, SQLAlchemy 2.0 | Relational database with typed ORM persistence |
| **Data Validation** | Pydantic v2 | Strict schema validation and structured JSON extraction |

---

## 🧩 LangGraph Tools

1. **`log_interaction(message: str)`**: Parses unstructured text, resolves dates, extracts all 9 CRM fields, and writes to PostgreSQL.
2. **`search_interactions(query: str, hcp_name: str)`**: Searches records filtered by doctor name or keywords.
3. **`edit_interaction(interaction_id, sentiment, next_action, ...)`**: Updates specific fields for an existing interaction in PostgreSQL.
4. **`suggest_followup(interaction_id, hcp_name)`**: Fetches interaction context and generates actionable next steps.
5. **`generate_email(interaction_id, hcp_name)`**: Drafts a personalized follow-up email tailored to the interaction.

---

## 🗄️ Database Schema

### Table: `interactions`
```sql
CREATE TABLE interactions (
    id SERIAL PRIMARY KEY,
    hcp_name VARCHAR(255) NOT NULL,
    interaction_date DATE,
    interaction_type VARCHAR(100),
    summary TEXT,
    sentiment VARCHAR(50),
    products_discussed TEXT,
    materials_shared TEXT,
    follow_up_date DATE,
    next_action TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 📁 Project Structure

```
AI-CRM-HCP/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── extraction_schema.py   # Pydantic extraction schema
│   │   │   ├── extractor.py           # Date-aware structured extractor
│   │   │   ├── graph.py               # LangGraph ReAct agent definition
│   │   │   ├── llm.py                 # Groq LLM setup
│   │   │   ├── prompts.py             # Agent system prompt & tool selection rules
│   │   │   └── tools.py               # 5 LangGraph agent tools
│   │   ├── api/
│   │   │   ├── chat.py                # POST /chat/ endpoint with tool payload interception
│   │   │   └── routes.py              # REST CRUD endpoints (/interactions)
│   │   ├── database/
│   │   │   └── db.py                  # SQLAlchemy engine & session factory
│   │   ├── models/
│   │   │   └── interaction.py         # SQLAlchemy Interaction model
│   │   ├── schemas/
│   │   │   └── interaction.py         # Pydantic request/response schemas
│   │   ├── services/
│   │   │   └── interaction_service.py # PostgreSQL CRUD & search service
│   │   └── main.py                    # FastAPI application & CORS setup
│   ├── .env.example
│   ├── Procfile                       # Deployment process definition
│   ├── requirements.txt               # Backend Python dependencies
│   └── test_all_features.py           # Automated test suite
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── api.ts                 # Axios client with VITE_API_URL fallback
│   │   ├── components/
│   │   │   ├── ChatPanel.tsx          # AI Assistant panel with Markdown & quick chips
│   │   │   └── InteractionForm.tsx    # Controlled Interaction Details form with sync
│   │   ├── pages/
│   │   │   └── Dashboard.tsx          # Split dashboard with system health pill
│   │   ├── redux/
│   │   │   ├── chatSlice.ts           # Chat message state
│   │   │   ├── interactionSlice.ts    # Interaction form state & field updater
│   │   │   └── store.ts               # Redux store configuration
│   │   ├── styles/
│   │   │   ├── chat.css               # Modern chat bubbles, animations & chips
│   │   │   ├── dashboard.css          # Header, split layout & responsive grid
│   │   │   └── interaction.css        # Form styling, badges & section dividers
│   │   ├── types/
│   │   │   └── interaction.ts         # TypeScript interfaces
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── .env.example
│   ├── package.json
│   ├── tsconfig.json
│   ├── vercel.json                    # Vercel SPA routing
│   └── vite.config.ts
├── render.yaml                        # Render Blueprint for Backend + PostgreSQL
├── .gitignore
└── README.md
```

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js 18+ & npm
- PostgreSQL database

---

### 1. Backend Setup

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create `.env` file based on `.env.example`:
   ```env
   DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_crm_hcp
   GROQ_API_KEY=your_groq_api_key_here
   MODEL_NAME=openai/gpt-oss-120b
   ```

5. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   API Docs available at: `http://127.0.0.1:8000/docs`

---

### 2. Frontend Setup

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```

2. Install npm packages:
   ```bash
   npm install
   ```

3. Create `.env` file based on `.env.example`:
   ```env
   VITE_API_URL=http://127.0.0.1:8000
   ```

4. Start the Vite development server:
   ```bash
   npm run dev
   ```
   Web App available at: `http://localhost:5173`

---

## 🧪 Testing

Run the comprehensive end-to-end automated test suite:
```bash
cd backend
python test_all_features.py
```

Run frontend production build verification:
```bash
cd frontend
npm run build
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check endpoint |
| `GET` | `/db-test` | PostgreSQL database connection test |
| `POST` | `/chat/` | AI Agent chat & interaction processing |
| `GET` | `/interactions/` | List all interactions (supports `?search=` and `?hcp_name=`) |
| `GET` | `/interactions/latest` | Fetch the most recent interaction |
| `GET` | `/interactions/{id}` | Fetch a specific interaction by ID |
| `PUT` | `/interactions/{id}` | Update an interaction record |
| `DELETE` | `/interactions/{id}` | Delete an interaction record |

---

## 💬 Example AI Prompts

- **Log a Meeting**:
  > *"I met Dr. Sita Reddy today at Apollo Hospital. We discussed CardioX for hypertension. She was very interested in the product. I shared a brochure and sample pack. We agreed to meet again on 20th July for a product demonstration."*
- **View All Logs**:
  > *"Show all interactions"*
- **Search Doctor**:
  > *"Show interactions with Dr. Sita Reddy"*
- **Edit Interaction**:
  > *"Change interaction 1 sentiment to Positive and set the next action to schedule a product demo."*
- **Follow-up Suggestions**:
  > *"Suggest follow-up actions for Dr. Sita Reddy."*
- **Draft Follow-up Email**:
  > *"Generate a follow-up email for Dr. Sita Reddy regarding CardioX."*

---

## 🌐 Deployment

### Frontend (Vercel)
1. Import repository in [Vercel](https://vercel.com).
2. Set Root Directory to `frontend`.
3. Configure Environment Variable: `VITE_API_URL=https://your-backend.onrender.com`.
4. Deploy.

### Backend (Render)
1. Create a Blueprint or Web Service in [Render](https://render.com) using `render.yaml` or connecting the repository.
2. Set Root Directory to `backend`.
3. Configure Environment Variables: `DATABASE_URL`, `GROQ_API_KEY`, `MODEL_NAME`.
4. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

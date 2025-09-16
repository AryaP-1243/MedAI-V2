🏥 MedAssist AI – v2

**MedAssist v2** is the upgraded version of the original AI-powered medical assistant. It features a smart, interactive UI, OTP-based login, personalised health scoring using AI, and real-time medical suggestions via a conversational interface.

This version introduces a structured backend using FastAPI + Groq LLM and a visually enhanced frontend with voice/text input.

---

🚀 What’s New in v2

- ✅ OTP-based login via phone/email (mock)
- 🧠 AI health score generation from food history (Groq-powered)
- 💬 Personalized doctor-like medicine & symptom suggestions
- 🎉 Confetti animation for high health scores (≥80)
- 🩺 Real-time voice/text input with smooth UI transitions
- 🔎 Dynamic query labeling & sidebar interaction history

---

🧰 Tech Stack

| Layer        | Technologies Used                                  |
|--------------|-----------------------------------------------------|
| Frontend     | React, TailwindCSS, Vite, PWA                      |
| Backend      | FastAPI, Groq LLM (OpenAI-compatible)              |
| Voice Input  | Web Speech API                                     |
| Auth & DB    | Supabase (mock OTP), localStorage                  |
| Deployment   | GitHub Pages (frontend), Render (backend)          |


## Documentation

Comprehensive documentation with examples is available in `docs/`:

- Quickstart and usage overview: `docs/README.md`
- Python module reference: `docs/reference/`
- FastAPI endpoints: `docs/api/fastapi_bridge.md`

Open `docs/README.md` to get started.


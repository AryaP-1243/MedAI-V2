MedAssist API Bridge (FastAPI)

Base URL
- Local: `http://localhost:8000`

Health
- GET `/` → Health check
  - 200 Example
    ```json
    {"status":"healthy","message":"MedAssist API Bridge is running"}
    ```

Auth
- POST `/api/auth/login`
  - Body
    ```json
    {"username":"demo_user","password":"demo123"}
    ```
  - 200 Example (demo)
    ```json
    {"success":true,"user":{"username":"demo_user","name":"Demo User","email":"demo@healthapp.com"}}
    ```

Health Data
- POST `/api/health-data` (user_id query param optional, default 1)
  - Body
    ```json
    {"date":"2025-09-16","sleep":7.5,"diet":7,"activity":6,"stress":4,"notes":"ok"}
    ```
- GET `/api/health-data` (user_id, days)
- GET `/api/health-data/latest` (user_id)

AI Chat
- POST `/api/chat/message` (user_id)
  - Body
    ```json
    {"message":"I have a headache"}
    ```
- GET `/api/chat/messages` (user_id)

Medical AI
- POST `/api/medical/symptom-analysis`
  - Body fields: `symptoms, severity, duration, allergies?, current_meds?, age_group`
- POST `/api/medical/health-score`
  - Body fields: `sleep_hours, water_intake, exercise_minutes, stress_level, mood_rating`
- POST `/api/medical/mental-health`
  - Body fields: `mood_description, mood_triggers[], energy_level, anxiety_level`
- POST `/api/medical/food-analysis`
  - Body fields: `meal_description, meal_type, portion_size, dietary_goals[], dietary_restrictions[], activity_level`
- POST `/api/medical/medication-check`
  - Body fields: `medication_name, symptoms_experienced?, dosage?, duration, other_medications?, medical_conditions?`

Analytics
- GET `/api/analytics/trends` (user_id, days)
- GET `/api/analytics/snn-analysis` (user_id, days)

Gamification
- GET `/api/gamification/dashboard` (user_id)

Notes
- In demo mode (when backing services fail), endpoints return mock data.
- Ensure `DATABASE_URL` and `GEMINI_API_KEY` for full functionality.


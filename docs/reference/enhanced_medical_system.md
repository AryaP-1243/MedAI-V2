EnhancedMedicalSystem

High-level UI workflows that orchestrate AI analysis and Streamlit UI.

Class: EnhancedMedicalSystem()
- __init__()
  - Instantiates `AdvancedAIChatHandler`

Public Methods
- show_symptom_to_medicine_engine(user_id: int)
  - Streamlit form for symptom analysis; uses AI to generate assessment
  - Usage: call inside a Streamlit app callback

- show_health_score_engine(user_id: int)
  - Collects daily inputs and calculates a weighted health score (0-100)
  - Calls `calculate_health_score` and uses AI for advice

- calculate_health_score(sleep, water, exercise, stress, mood) -> int
  - Computes weighted score; mood is one of: "😄 Excellent", "😊 Good", "😐 Neutral", "😔 Low", "😢 Very Low"
  - Example
    ```python
    system = EnhancedMedicalSystem()
    score = system.calculate_health_score(7.5, 8, 30, 4, "😊 Good")
    ```

- show_mental_health_assistant(user_id: int)
  - Tabs for mood analysis, guided meditation, and wellness tips (AI-backed)

- show_food_analyzer(user_id: int)
  - Nutrition analysis for meals; provides alternatives

- show_side_effect_checker(user_id: int)
  - Medication analysis and safety guidance

- show_medical_search_assistant(user_id: int)
  - Research assistant producing structured content using AI

Dependencies
- Streamlit runtime context required for UI methods
- `AdvancedAIChatHandler` requires `GEMINI_API_KEY`


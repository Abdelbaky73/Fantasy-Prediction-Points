# Fantasy Premier League (FPL) Predictor

A machine learning project that predicts the future points of Fantasy Premier League (FPL) players using historical data and upcoming fixtures. It includes data fetching, processing, machine learning (Random Forest), and a FastAPI web interface.

## Project Structure

- **Data Fetching:** Scripts like `fetch_data.py`, `fetch_history.py`, and `fetch_fixtures.py` pull the latest information from the official FPL API.
- **Database Management:** `create_db.py` and `fill_db.py` handle the creation and population of the local SQLite database (`fpl_data.db`).
- **Machine Learning:** `train_model.py` trains a Random Forest Regressor using player form, price, position, and upcoming opponent strength. The trained model is saved as `fpl_model.pkl`.
- **API (Web Server):** `api.py` uses FastAPI to serve the predictions. 

## Setup & Installation

1. **Install Dependencies:**
   Ensure you have the required Python packages installed.
   ```bash
   pip install fastapi uvicorn sqlite3 pandas scikit-learn joblib
   ```

2. **Initialize Database:**
   Run the database creation and data fetching scripts.
   ```bash
   python create_db.py
   python fill_db.py
   python fetch_data.py
   python fetch_history.py
   python fetch_fixtures.py
   ```

3. **Train the Model:**
   This will create `fpl_model.pkl`.
   ```bash
   python train_model.py
   ```

4. **Run the API:**
   Start the FastAPI server.
   ```bash
   uvicorn api:app --reload
   ```

## API Usage

Once the server is running, you can access the API endpoints:

- **Home:** `GET /` -> Health check to see if the server is live.
- **Predict:** `GET /predict/{player_id}` -> Returns the predicted points for a given player ID in their next match.

Example Response:
```json
{
  "player": "Mohamed Salah",
  "predicted_points": 7.5,
  "next_opponent_id": 14,
  "is_home_game": true
}
```

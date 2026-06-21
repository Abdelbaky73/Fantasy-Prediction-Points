from fastapi import FastAPI, HTTPException
import sqlite3
import joblib
import pandas as pd

app = FastAPI()

# 1. Load the AI Brain once when the server starts
print("Loading AI Model...")
model = joblib.load('fpl_model.pkl')
print("Model Loaded Successfully!")

def get_db_connection():
    conn = sqlite3.connect("fpl_data.db")
    conn.row_factory = sqlite3.Row # This lets us access columns by name (row['id'])
    return conn

@app.get("/")
def home():
    return {"message": "FPL Predictor is LIVE! Go to /predict/{player_id} to use it."}

@app.get("/predict/{player_id}")
def predict(player_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()

    # A. Get Player Name, Price, and Position ID
    player = cursor.execute("SELECT name, team_id, price, position_id FROM players WHERE id = ?", (player_id,)).fetchone()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    player_name = player['name']
    team_id = player['team_id']
    price = player['price']
    position_id = player['position_id']

    # B. Calculate Form (Last 3 and Last 5 games) from History where player actually played (minutes > 0)
    # We query the history table specifically for this player
    form_query = """
    SELECT total_points FROM player_history 
    WHERE player_id = ? AND minutes > 0
    ORDER BY gameweek DESC
    """
    history = cursor.execute(form_query, (player_id,)).fetchall()
    
    if len(history) < 5:
        return {"error": "Not enough match history where the player played to predict."}

    # Calculate averages manually from the list
    points_last_3 = [row['total_points'] for row in history[:3]]
    points_last_5 = [row['total_points'] for row in history[:5]]
    
    avg_form_3 = sum(points_last_3) / 3
    avg_form_5 = sum(points_last_5) / 5

    # C. Find Next Opponent from the Schedule
    # Check if the player's team is Home (team_h) or Away (team_a) in the next match
    fixture = cursor.execute("""
        SELECT * FROM next_fixtures 
        WHERE team_h = ? OR team_a = ? 
        ORDER BY event ASC LIMIT 1
    """, (team_id, team_id)).fetchone()

    if not fixture:
        return {"error": "No upcoming match found."}

    # Determine if Home or Away
    if fixture['team_h'] == team_id:
        was_home = 1
        opponent_team = fixture['team_a']
    else:
        was_home = 0
        opponent_team = fixture['team_h']

    # D. Ask the AI
    # We must give the AI the data in the EXACT same order we trained it:
    # [form_last_3, form_last_5, was_home, opponent_team, price, position_id]
    features = [[avg_form_3, avg_form_5, was_home, opponent_team, price, position_id]]
    
    # The model returns a list like [5.4], we want just the number 5.4
    prediction = model.predict(features)[0]

    return {
        "player": player_name,
        "predicted_points": round(prediction, 1),
        "next_opponent_id": opponent_team,
        "is_home_game": bool(was_home)
    }
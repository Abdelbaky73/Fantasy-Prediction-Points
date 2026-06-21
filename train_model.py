import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import joblib
import sqlite3

def train():
    # 1. LOAD DATA
    conn = sqlite3.connect("fpl_data.db")
    
    # Join player_history with players to include price and position features,
    # and filter for games where the player actually played (minutes > 0)
    query = """
    SELECT 
        h.total_points as target, -- This is what we want to predict (Y)
        
        -- These are the inputs (X)
        AVG(h.total_points) OVER (PARTITION BY h.player_id ORDER BY h.gameweek ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING) as form_last_3,
        AVG(h.total_points) OVER (PARTITION BY h.player_id ORDER BY h.gameweek ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING) as form_last_5,
        h.was_home,
        h.opponent_team,
        p.price,
        p.position_id
    FROM player_history h
    JOIN players p ON h.player_id = p.id
    WHERE h.minutes > 0
    ORDER BY h.player_id, h.gameweek
    """
    
    # Load and clean (remove rows with missing data)
    df = pd.read_sql_query(query, conn).dropna()
    
    # 2. SEPARATE FEATURES (X) AND TARGET (y)
    X = df[['form_last_3', 'form_last_5', 'was_home', 'opponent_team', 'price', 'position_id']]
    y = df['target']

    # 3. SPLIT: 80% for studying, 20% for the exam
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 4. TRAIN THE MODEL
    print(f"Training on {len(X_train)} examples... (This might take a moment)")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 5. TEST THE MODEL
    predictions = model.predict(X_test)
    error = mean_absolute_error(y_test, predictions)
    
    print(f"\nModel Trained Successfully!")
    print(f"Average Error: {error:.2f} points")
    print("Interpretation: On average, the AI's prediction is off by this amount.")

    # 6. SAVE THE BRAIN
    # We save the trained model to a file so the Website can use it later
    joblib.dump(model, 'fpl_model.pkl')
    print("Model saved to 'fpl_model.pkl'")

if __name__ == "__main__":
    train()
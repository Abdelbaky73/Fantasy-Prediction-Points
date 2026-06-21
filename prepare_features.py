import sqlite3
import pandas as pd

def generate_training_data():
    conn = sqlite3.connect("fpl_data.db")
    
    # We use SQL Window Functions here.
    # This calculates the average points for the last 3 rows (games) per player.
    query = """
    SELECT 
        h.player_id,
        h.gameweek,
        h.total_points as actual_points,
        
        -- Feature 1: Average points in last 3 games (The "Form" metric)
        AVG(h.total_points) OVER (
            PARTITION BY h.player_id 
            ORDER BY h.gameweek 
            ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING
        ) as form_last_3,
        
        -- Feature 2: Average points in last 5 games (The "Class" metric)
        AVG(h.total_points) OVER (
            PARTITION BY h.player_id 
            ORDER BY h.gameweek 
            ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
        ) as form_last_5,

        h.was_home,
        h.opponent_team
        
    FROM player_history h
    ORDER BY h.player_id, h.gameweek
    """
    
    # Load this directly into a Pandas DataFrame (perfect for ML)
    df = pd.read_sql_query(query, conn)
    
    # Clean up: The first few games for every player will be NaN (empty)
    # because you can't have a "Last 3 games" average in Week 1.
    df = df.dropna()
    
    print("Training Data Created!")
    print(df.head())
    
    return df

if __name__ == "__main__":
    generate_training_data()
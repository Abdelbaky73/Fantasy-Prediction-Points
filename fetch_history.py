import sqlite3
import requests
import time
import sys

# Ensure stdout supports UTF-8 to prevent encoding crashes on Windows with non-ASCII player names
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def update_player_history():
    # 1. Connect to the database
    conn = sqlite3.connect("fpl_data.db")
    cursor = conn.cursor()

    # 2. Create the 'player_history' table
    # This stores the specific stats for every single match
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_id INTEGER,
        gameweek INTEGER,
        total_points INTEGER,
        minutes INTEGER,
        was_home BOOLEAN,
        opponent_team INTEGER,
        FOREIGN KEY (player_id) REFERENCES players (id),
        UNIQUE(player_id, gameweek)
    )
    """)
    
    # 3. Get list of players who already have history in the DB
    cursor.execute("SELECT DISTINCT player_id FROM player_history")
    completed_players = {row[0] for row in cursor.fetchall()}

    # 4. Get list of players
    cursor.execute("SELECT id, name FROM players")
    all_players = cursor.fetchall()

    print(f"Found {len(all_players)} players. {len(completed_players)} already updated. Starting history fetch...")

    # --- THE LOOP ---
    # We only take the first 50 players [:50] for this test run
    for player_id, player_name in all_players: 
        if player_id in completed_players:
            continue

        url = f"https://fantasy.premierleague.com/api/element-summary/{player_id}/"
        
        success = False
        # Retry up to 3 times for transient connection issues
        for attempt in range(3):
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    history = data['history'] # The list of past matches
                    
                    for match in history:
                        cursor.execute("""
                            INSERT OR REPLACE INTO player_history 
                            (player_id, gameweek, total_points, minutes, was_home, opponent_team)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            player_id,
                            match['round'],
                            match['total_points'],
                            match['minutes'],
                            match['was_home'],
                            match['opponent_team']
                        ))
                    print(f"Updated history for: {player_name}")
                    success = True
                    break
                else:
                    print(f"Attempt {attempt+1} failed with status {response.status_code} for: {player_name}")
            except Exception as e:
                print(f"Attempt {attempt+1} failed with error '{e}' for: {player_name}")
            
            # Wait a bit before retrying
            time.sleep(1.0)
            
        if not success:
            print(f"FAILED to fetch history for player: {player_name} (ID: {player_id})")

        # IMPORTANT: Pause for 0.1s so we don't get banned by the API
        time.sleep(0.1)

    conn.commit()
    conn.close()
    print("SUCCESS: History data saved!")

if __name__ == "__main__":
    update_player_history()
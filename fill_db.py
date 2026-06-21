import requests
import sqlite3

def fetch_and_fill():
    # --- STEP 1: EXTRACT (Get the data) ---
    print("Fetching data from FPL API...")
    url = "https://fantasy.premierleague.com/api/bootstrap-static/"
    response = requests.get(url)
    
    if response.status_code != 200:
        print("Error fetching data.")
        return

    data = response.json()
    teams = data['teams']
    players = data['elements']

    # --- STEP 2: CONNECT TO DATABASE ---
    connection = sqlite3.connect("fpl_data.db")
    cursor = connection.cursor()

    print("Connected to database. Starting insertion...")

    # --- STEP 3: LOAD TEAMS ---
    # We use 'INSERT OR REPLACE' so if you run this twice, it updates instead of crashing
    for team in teams:
        cursor.execute("""
            INSERT OR REPLACE INTO teams (id, name, short_name)
            VALUES (?, ?, ?)
        """, (team['id'], team['name'], team['short_name']))

    print(f"Inserted {len(teams)} teams.")

    # --- STEP 4: LOAD PLAYERS (With Transformation) ---
    for player in players:
        # TRANSFORM: Convert price from 125 to 12.5
        real_price = player['now_cost'] / 10.0
        
        cursor.execute("""
            INSERT OR REPLACE INTO players 
            (id, name, position_id, team_id, price, total_points, goals, assists, minutes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            player['id'], 
            player['web_name'], 
            player['element_type'], 
            player['team'], 
            real_price, 
            player['total_points'], 
            player['goals_scored'], 
            player['assists'], 
            player['minutes']
        ))

    print(f"Inserted {len(players)} players.")

    # --- COMMIT AND CLOSE ---
    connection.commit()
    connection.close()
    print("SUCCESS: Database successfully updated!")

# Run the function
if __name__ == "__main__":
    fetch_and_fill()
import requests
import sqlite3

def fetch_fixtures():
    # 1. Fetch all fixtures from FPL
    print("Fetching full schedule...")
    url = "https://fantasy.premierleague.com/api/fixtures/"
    response = requests.get(url)
    fixtures = response.json()

    # 2. Connect to DB
    conn = sqlite3.connect("fpl_data.db")
    cursor = conn.cursor()

    # 3. Create a table for UPCOMING matches
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS next_fixtures (
        id INTEGER PRIMARY KEY,
        event INTEGER, -- The Gameweek number
        team_h INTEGER, -- Home Team ID
        team_a INTEGER, -- Away Team ID
        kickoff_time TEXT
    )
    """)

    # Clear old fixtures to ensure completed matches are removed
    cursor.execute("DELETE FROM next_fixtures")

    # 4. Save only FUTURE matches (where finished=False)
    count = 0
    for match in fixtures:
        if match['finished'] == False and match['event'] is not None:
            cursor.execute("""
                INSERT OR REPLACE INTO next_fixtures (id, event, team_h, team_a, kickoff_time)
                VALUES (?, ?, ?, ?, ?)
            """, (match['id'], match['event'], match['team_h'], match['team_a'], match['kickoff_time']))
            count += 1

    conn.commit()
    conn.close()
    print(f"SUCCESS: Saved {count} upcoming matches to the database!")

if __name__ == "__main__":
    fetch_fixtures()
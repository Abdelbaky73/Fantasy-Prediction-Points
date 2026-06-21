import requests
import json

# 1. The "Secret" Endpoint
url = "https://fantasy.premierleague.com/api/bootstrap-static/"

# 2. Fetch the data
print(f"Fetching data from {url}...")
response = requests.get(url)

if response.status_code != 200:
    print(f"Error: Failed to fetch data. Status code: {response.status_code}")
    exit()

data = response.json()

# 3. Understand the structure
# 'elements' is FPL speak for "Players"
players = data['elements']
# 'teams' is FPL speak for "Clubs" (Arsenal, Liverpool, etc.)
teams = data['teams']

print(f"Success! Found {len(players)} players and {len(teams)} teams.")

# 4. Let's inspect ONE player to see what data we have
# We'll look at the first player in the list (usually from Arsenal due to alphabetical order)
sample_player = players[0]

print("\n--- SAMPLE PLAYER DATA ---")
print(f"Name: {sample_player['web_name']}")
print(f"Team ID: {sample_player['team']}")
print(f"Position ID: {sample_player['element_type']}") # 1=GK, 2=DEF, 3=MID, 4=FWD
print(f"Price: £{sample_player['now_cost'] / 10}m") # Price is stored as 120 for 12.0m
print(f"Total Points: {sample_player['total_points']}")
print(f"Goals: {sample_player['goals_scored']}")
print(f"Assists: {sample_player['assists']}")
import sqlite3
import sys

def find_player(name_part):
    conn = sqlite3.connect("fpl_data.db")
    cursor = conn.cursor()
    
    # Search for any name that looks like the input
    cursor.execute("SELECT id, name, team_id FROM players WHERE name LIKE ?", (f'%{name_part}%',))
    results = cursor.fetchall()
    
    print(f"\n--- Results for '{name_part}' ---")
    print(f"{'ID':<5} {'NAME':<20} {'TEAM ID'}")
    print("-" * 35)
    for row in results:
        print(f"{row[0]:<5} {row[1]:<20} {row[2]}")
    conn.close()

if __name__ == "__main__":
    # You can type the name when you run the script
    if len(sys.argv) > 1:
        search_name = sys.argv[1]
        find_player(search_name)
    else:
        print("Please provide a name. Usage: python find_id.py Salah")
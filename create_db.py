import sqlite3

# 1. Create (or connect to) the database file
connection = sqlite3.connect("fpl_data.db")
cursor = connection.cursor()

# 2. Write the SQL to create the TEAMS table
# We use "IF NOT EXISTS" so you can run this script multiple times safely
cursor.execute("""
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    short_name TEXT
)
""")

# 3. Write the SQL to create the PLAYERS table
# Notice the FOREIGN KEY linking team_id to the teams table
cursor.execute("""
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    position_id INTEGER,
    team_id INTEGER,
    price REAL,
    total_points INTEGER,
    goals INTEGER,
    assists INTEGER,
    minutes INTEGER,
    FOREIGN KEY (team_id) REFERENCES teams (id)
)
""")

# 4. Save (Commit) the changes and close
connection.commit()
connection.close()

print("Database 'fpl_data.db' created successfully with empty tables!")
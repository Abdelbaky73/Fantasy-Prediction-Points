import sqlite3

conn = sqlite3.connect("fpl_data.db")
cursor = conn.cursor()

# 1. We specify the exact order we want: Name, Price, Points, Goals
query = """
    SELECT name, price, total_points, goals 
    FROM players 
    ORDER BY total_points DESC 
    LIMIT 10
"""

cursor.execute(query)
results = cursor.fetchall()

print(f"{'NAME':<15} {'PRICE':<8} {'PTS':<5} {'GOALS'}")
print("-" * 45)

for row in results:
    # row[0] = name
    # row[1] = price (Because we put 'price' second in the query above)
    # row[2] = total_points
    # row[3] = goals
    print(f"{row[0]:<15} £{row[1]:<7.1f} {row[2]:<5} {row[3]}")

conn.close()
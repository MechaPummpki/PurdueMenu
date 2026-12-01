import sqlite3
from datetime import date
from pathlib import Path
from flask import Flask, abort, render_template

app = Flask(__name__, template_folder="template")
PATH = Path(__file__).resolve().parents[1] / "menus.db" # Connect it to the database that was created by the scraper.py file, which is in the parent directory

# Gets the database connection, returns an error message if the database doesn't exist
def get_db():
    if not PATH.is_file():
        abort(503, description="Menu database not found. Use scraper.py first.") # To tell the user why it might not be working
    conn = sqlite3.connect(PATH)
    conn.row_factory = sqlite3.Row# Lets you use row["name"] instead of row[0] so you can access the columns by name instead of by index
    return conn

@app.route("/")
# Reads the database and displays the menu in the specified order
def index():
    conn = get_db()
    try:  # Order by hall, date, meal, station, item so that the menu is displayed in a logical order
          # The FROM and SELECT statements are used to join the two tables together, so that the item name is displayed instead of the item_id
        rows = conn.execute(""" 
            SELECT me.hall, me.date, me.meal, me.station, i.name AS item
            FROM menu_entry me
            JOIN item i ON i.id = me.item_id
            WHERE me.date >= ?
            ORDER BY me.hall, me.date, me.meal, me.station, i.name
        """, (date.today().isoformat(),)).fetchall()  # Scraper doesn't delete old rows, so the WHERE clause prevents it from growing with each use
    finally:
        conn.close()

    # Groups each item into {hall: {date: {meal: {station: [items]}}}} for the template.
    menu = {}
    for r in rows:
        stations = (
            menu.setdefault(r["hall"], {})
            .setdefault(r["date"], {})
            .setdefault(r["meal"], {})
        )
        stations.setdefault(r["station"], []).append(r["item"])
    return render_template("index.html", menu=menu)

if __name__ == "__main__":
    app.run(debug=True) # So it shows error messages for the user
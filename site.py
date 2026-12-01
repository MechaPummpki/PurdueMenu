import sqlite3
from datetime import date
from pathlib import Path
from flask import Flask, abort, redirect, render_template, url_for

DIRECTORY = Path(__file__).resolve().parent
site = Flask(
    __name__,
    template_folder=str(DIRECTORY / "template"),
    static_folder=str(DIRECTORY / "static"),
)
PATH = DIRECTORY.parent / "menus.db" # Connects it to the database that was created by scraper.py

# Gets the database connection, returns an error message if the database doesn't exist
def get_db():
    if not PATH.is_file():
        abort(503, description="Menu database not found. Use scraper.py first.") # To tell the user why it might not be working
    conn = sqlite3.connect(PATH)
    conn.row_factory = sqlite3.Row# Lets you use row["name"] instead of row[0] so you can access the columns by name instead of by index
    return conn

@site.route("/")
# Reads the database and displays the menu in the specified order
def index():
    conn = get_db()
    try:  # Order by hall, date, meal, station, item so that the menu is displayed in a logical order
          # The FROM and SELECT statements are used to join the two tables together, so that the item name is displayed instead of the item_id
        rows = conn.execute(""" 
            SELECT me.hall, me.date, me.meal, me.station, i.name AS item,
                   i.id AS item_id,
                   CASE WHEN f.item_id IS NULL THEN 0 ELSE 1 END AS is_favorite
            FROM menu_entry me
            JOIN item i ON i.id = me.item_id
            LEFT JOIN favorite f ON f.item_id = i.id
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
        stations.setdefault(r["station"], []).append({
            "id": r["item_id"],
            "name": r["item"],
            "is_favorite": bool(r["is_favorite"]),
        })
    return render_template("index.html", menu=menu)


@site.route("/favorites/<int:item_id>/toggle", methods=["POST"])
# Toggles a favorite item using its item_id, if already favorited it gets unfavorited
def toggle_favorite(item_id):
    conn = get_db()
    try:
        item = conn.execute(
            "SELECT id FROM item WHERE id = ?", (item_id,)
        ).fetchone()
        if item is None:
            abort(404)

        favorite = conn.execute(
            "SELECT 1 FROM favorite WHERE item_id = ?", (item_id,)
        ).fetchone()
        if favorite:
            conn.execute("DELETE FROM favorite WHERE item_id = ?", (item_id,))
        else:
            conn.execute("INSERT INTO favorite (item_id) VALUES (?)", (item_id,))
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    site.run(debug=True) # So it shows error messages for the user
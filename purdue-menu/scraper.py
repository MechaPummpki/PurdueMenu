#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 07:49:43 2026

@author: gustavosanchez
"""
import sqlite3
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote
import requests

URL = "https://api.hfs.purdue.edu/menus/v2/locations"
HALL = input("Dining hall(Earhart/Wiley/Windsor/Ford/Hillenbrand): ")                 
MEAL_PERIODS = [input("Meal (breakfast, lunch, dinner): ").strip().lower()]  
PATH = Path(__file__).resolve().parents[1] / "menus.db" # Database is created in parent directory so other .py files can access it

HEADERS = {
    "User": "dining-menu-project",
    "Accept": "application/json",
}

# Returns the parsed JSON or None if the request fails
def fetch_menu(day, meal): 
    url = f"{URL}/{quote(HALL, safe='')}/{day:%m-%d-%Y}/"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()
    except (requests.exceptions.RequestException, ValueError) as e:
        print(f"  Failed for {day} {meal}: {e}")
        return None

# Puts the parsed text into the same format of text as the database, while also removing whitespace and newlines
def normalize(text): 
    return " ".join(text.split()).strip() 

# Turns the parsed JSON into a list of meal entries, each item in the list is a dictionary that stores the parameters of the menu item
def parse_menu(data, day, meal):
   entries = []
   for meal_data in data["Meals"]:
       if meal_data["Name"].casefold() != meal.casefold():
           continue
       for station in meal_data["Stations"]:
           for item in station["Items"]:
               entries.append({
                   "hall": HALL,
                   "date": day.isoformat(),
                   "meal": meal,
                   "station": normalize(station["Name"]),
                   "item": normalize(item["Name"]),
               })
   return entries

# Creates three different tables for the item, its parameters, and if it's a favorite or not within the database
def init_db(conn): 
   conn.executescript("""
   CREATE TABLE IF NOT EXISTS item (
       id INTEGER PRIMARY KEY,
       name TEXT UNIQUE NOT NULL
   );
   CREATE TABLE IF NOT EXISTS menu_entry (
       id INTEGER PRIMARY KEY,
       hall TEXT NOT NULL,
       date TEXT NOT NULL,
       meal TEXT NOT NULL,
       station TEXT NOT NULL DEFAULT '',
       item_id INTEGER NOT NULL REFERENCES item(id),
       UNIQUE (hall, date, meal, station, item_id)
   );
   CREATE TABLE IF NOT EXISTS favorite (
       item_id INTEGER PRIMARY KEY REFERENCES item(id)
   );
   """) # NULL would let duplicate entries be added, UNIQUE and TEXT NOT NULL prevents that from happening by making sure that the item is unique and not empty
   conn.commit()

# Saves the entries into the database, ignores duplicates
def save_entries(conn, entries):
   for e in entries:
       conn.execute("INSERT OR IGNORE INTO item (name) VALUES (?)", (e["item"],))
       item_id = conn.execute(
           "SELECT id FROM item WHERE name = ?", (e["item"],)
       ).fetchone()[0]
       conn.execute(
           """INSERT OR IGNORE INTO menu_entry (hall, date, meal, station, item_id)
              VALUES (?, ?, ?, ?, ?)""", # So you can rerun the scraper without it crashing because of duplicates
           (e["hall"], e["date"], e["meal"], e["station"], item_id),
       )
   conn.commit()

# Repeats the previous functions for the next 6 days
def scrape_week(conn): 
   today = date.today()
   for offset in range(7):
       day = today + timedelta(days=offset)
       print(f"Scraping {day}...")
       for meal in MEAL_PERIODS:
           data = fetch_menu(day, meal)
           if data is None:
               continue                         
           try:
               entries = parse_menu(data, day, meal)
           except (KeyError, TypeError) as e:
               print(f"  Unexpected data format for {day} {meal}: {e}")
               continue
           save_entries(conn, entries)
           print(f"  {meal}: saved {len(entries)} items")
           time.sleep(1) # Delays between requests to avoid spamming the server                        

if __name__ == "__main__":
   conn = sqlite3.connect(PATH)
   init_db(conn)
   scrape_week(conn)
   conn.close()
   print("Finished collecting menu items.")
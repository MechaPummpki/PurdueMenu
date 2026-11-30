#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 07:49:43 2026

@author: gustavosanchez
"""
import sqlite3
import time
from datetime import date, timedelta
from urllib.parse import quote
import requests

BASE_URL = "https://api.hfs.purdue.edu/menus/v2/locations"
HALL = input("Dining hall(Earhart/Wiley/Windsor/Ford/Hillenbrand): ")                 
MEAL_PERIODS = [input("Meal (breakfast, lunch, dinner): ").strip().lower()]  
DB_PATH = "menus.db"

HEADERS = {
    "User": "dining-menu-project",
    "Accept": "application/json",
}

def fetch_menu(day, meal): # Returns the parsed JSON or None if the request fails
    url = f"{BASE_URL}/{quote(HALL, safe='')}/{day:%m-%d-%Y}/"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()
    except (requests.exceptions.RequestException, ValueError) as e:
        print(f"  Failed for {day} {meal}: {e}")
        return None

def normalize(text): # Puts the parsed text into the same format of text as the database, while also removing whitespace and newlines
    return " ".join(text.split()).strip() # Splits the string into seperate words and then combines them into a string again after removing newlines and whitespace

def parse_menu(data, day, meal): # Turns the parsed JSON into a list of meal entries, each item in the list is a dictionary that stores the parameters of the menu item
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

def init_db(conn): # Creates a database with three different tables for the item, its parameters, and if it's a favorite or not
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
   """)
   conn.commit()


def save_entries(conn, entries): # Saves the entries into the database, ignores duplicates
   for e in entries:
       conn.execute("INSERT OR IGNORE INTO item (name) VALUES (?)", (e["item"],))
       item_id = conn.execute(
           "SELECT id FROM item WHERE name = ?", (e["item"],)
       ).fetchone()[0]
       conn.execute(
           """INSERT OR IGNORE INTO menu_entry (hall, date, meal, station, item_id)
              VALUES (?, ?, ?, ?, ?)""",
           (e["hall"], e["date"], e["meal"], e["station"], item_id),
       )
   conn.commit()

def scrape_week(conn): # Repeats the previous functions for the next 6 days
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
           time.sleep(1)                        

if __name__ == "__main__":
   conn = sqlite3.connect(DB_PATH)
   init_db(conn)
   scrape_week(conn)
   conn.close()
   print("Finished collecting menu items.")
# PurdueMenu
Dining hall tracker that shows the weeks menus for Purdue's dining halls
## Problem:  
I've used the Purdue BoilerBites app for a while now, and it feels very clunky to use and a bit annoying to navigate. I want to make it easier for people to navigate the menus and see what food is available. 

## Solution:  
I want to solve the problem I have with the BoilerBites app by making a program that can scrape the dining hall sites and display the entire menu for the week, while allowing you to cycle through breakfast, lunch, and dinner easily and displaying your selected list of favorites at the top.  
<img width="932" height="502" alt="Screenshot 2026-11-30 at 11 48 13 PM" src="https://github.com/user-attachments/assets/6df5aaa7-ff06-4e75-a0a1-9302b062fca6" />


## Tech Stack:  
Languages: Python/Bash 

Imports: import sqlite3; import time; import requests; from urllib.parse import quote; from datetime import date, timedelta; from flask import Flask, render_template; from pathlib import Path;

UI: HTML and style.css

Data Storage: Database(menus.db)   

API: `https://api.hfs.purdue.edu/menus/v2/locations/<Dining Court>/<MM-DD-YYYY>/`  

## Build Plan:  
- Set up the Git Repo and environment
- Select dining hall
- Select between breakfast, lunch, and dinner
- Use a program to scrape the Purdue dining hall API
- Use a JSON parser to convert the data into Python format
- Save the data into tables
- Repeat 7 times for the whole week
- Display the week's menu
- Format with HTML and CSS

## Eisenhower Matrix:   
<img width="460" height="347" alt="Screenshot 2026-11-29 at 6 21 45 AM" src="https://github.com/user-attachments/assets/e4cf08f6-79aa-4416-a30c-868ca83511db" />

## Setup
Requires git and Python 3.9+   
In your Mac/Linux terminal:
- git clone https://github.com/MechaPummpki
- cd PurdueMenu
- python3 -m venv venv
- source venv/bin/activate
- python3 -m pip install -r requirements.txt
     
In your Windows terminal:
- git clone https://github.com/MechaPummpki
- cd PurdueMenu
- python -m venv venv
- venv\Scripts\activate
- python -m pip install -r requirements.txt

## Usage
Repeat this process in your terminal if you want to see a different menu or meal   
1. Load the menus:
- python3 scraper.py
2. Start the website:
- python3 site.py
3. Copy the http://{numbers}:5000 from your terminal into your browser.
4. Ctrl C to close

## Roadmap
- [x] Favorite foods/Notify them
- [ ] Diet/Allergy Tags
- [ ] Past Menus
- [ ] Multiple Dining Halls

##
Gustavo Sanchez, https://github.com/MechaPummpki

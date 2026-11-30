# PurdueMenu
Dining hall tracker that shows the weeks menus for Purdue's dining halls
## Problem:  
I've used the Purdue BoilerBites app for a while now, and it feels very clunky to use and a bit annoying to navigate. I want to make it easier for people to navigate the menus and see what food is available.  
## Solution:  
I want to solve the problem I have with the BoilerBites app by making a program that can scrape the dining hall sites and display the entire menu for the week, while allowing you to cycle through breakfast, lunch, and dinner easily and displaying your selected list of favorites at the top.  
<img width="791" height="325" alt="SystemDiagram" src="https://github.com/user-attachments/assets/2a9573ec-2bef-4f00-a290-705a735d5af9" />

## Tech Stack:  
Language: Python   

Imports: import sqlite3; import time; import requests; from urllib.parse import quote; from datetime import date, timedelta

UI Library: Reflex   

Data Storage: Database(menus.db)   

API: `https://api.hfs.purdue.edu/menus/v2/locations/<Dining Court>/<MM-DD-YYYY>/`  
For example, Windsor's menu for November 30, 2026 is at  
`https://api.hfs.purdue.edu/menus/v2/locations/Windsor/11-30-2026/`.  
The endpoint returns all meals for that date while the scraper filters for whatever meal you choose.
## Build Plan:  
- Set up the Git Repo and environment
- Select dining hall
- Select between breakfast, lunch, and dinner
- Use a program to scrape the Purdue dining hall API
- Use a JSON parser to convert the data into Python format
- Save the data into tables
- Repeat 7 times for the whole week
- Display the week's menu
- Format with a UI library
## Eisenhower Matrix:   
<img width="460" height="347" alt="Screenshot 2026-11-29 at 6 21 45 AM" src="https://github.com/user-attachments/assets/e4cf08f6-79aa-4416-a30c-868ca83511db" />

## Setup

## Usage

## Roadmap

##
Gustavo Sanchez, https://github.com/MechaPummpki

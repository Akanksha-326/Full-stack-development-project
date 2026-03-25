📦 Lost and Found Management System
📌 Project Overview

The Lost and Found Management System is a web-based application designed to efficiently manage lost and found items in institutions like colleges, schools, or workplaces.

It replaces traditional manual methods (registers/notice boards) with a digital system that allows easy reporting, tracking, and retrieval of items.

🎯 Objectives
To design a structured database for lost and found items
To create an ER model and convert it into relational tables
To implement CRUD operations using a backend API
To provide a user-friendly interface for interaction

🛠️ Technologies Used
🔹 Frontend
HTML
CSS
JavaScript
🔹 Backend
Python (Flask Framework)
Flask-CORS (for cross-origin requests)
dotenv (for environment variable management)
🔹 Database
MySQL
⚙️ Features
📥 Report lost items
📤 Report found items
🔍 View all lost/found items
🗂️ Store item details in a structured database
🔄 Easy retrieval and management of records

🗄️ Database Design
Main Entities:
Item
Finder
Claimant
Key Attributes:
Item Name
Category
Color
Date Found/Lost
Finder Details
🔗 API Endpoints (Flask)
Method	Endpoint	Description
GET	/items	Get all items
POST	/items	Add new item
GET	/items/<id>	Get item by ID
DELETE	/items/<id>	Delete item

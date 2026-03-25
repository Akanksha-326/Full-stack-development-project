from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

DB_HOST='localhost'
DB_USER='root'
DB_PASSWORD='Akanksha@123'
DB_NAME='LostFoundDB'

load_dotenv()

app = Flask(__name__)
CORS(app)

# ── DB Connection ──────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "LostFoundDB")
    )

# ── ITEMS ──────────────────────────────────────────────────
@app.route("/api/items", methods=["GET"])
def get_items():
    category = request.args.get("category")
    color    = request.args.get("color")
    location = request.args.get("location")
    search   = request.args.get("search")
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        query = """
            SELECT i.Item_ID, i.Item_Name, i.Category, i.Color, i.Date_Found,
                   f.Finder_Name, f.Finder_Phone, f.Finder_Email, f.Finder_Role,
                   l.Location_Name,
                   cr.Verification_Status
            FROM Item i
            JOIN Finder f ON i.Finder_ID = f.Finder_ID
            JOIN Location l ON i.Location_ID = l.Location_ID
            LEFT JOIN Claim_Request cr ON cr.Item_ID = i.Item_ID
            WHERE 1=1
        """
        params = []
        if category:
            query += " AND i.Category = %s"; params.append(category)
        if color:
            query += " AND i.Color = %s"; params.append(color)
        if location:
            query += " AND l.Location_Name = %s"; params.append(location)
        if search:
            query += " AND i.Item_Name LIKE %s"; params.append(f"%{search}%")
        query += " ORDER BY i.Date_Found DESC"
        cursor.execute(query, params)
        items = cursor.fetchall()
        for item in items:
            if item.get("Date_Found"):
                item["Date_Found"] = str(item["Date_Found"])
        cursor.close(); db.close()
        return jsonify(items)
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    try:
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT i.*, f.Finder_Name, f.Finder_Phone, f.Finder_Email, f.Finder_Role,
                   l.Location_Name, cr.Verification_Status, cr.Claim_Date,
                   o.Owner_Name, o.Owner_Phone, a.Admin_Name
            FROM Item i
            JOIN Finder f ON i.Finder_ID = f.Finder_ID
            JOIN Location l ON i.Location_ID = l.Location_ID
            LEFT JOIN Claim_Request cr ON cr.Item_ID = i.Item_ID
            LEFT JOIN Owner o ON cr.Owner_ID = o.Owner_ID
            LEFT JOIN Admin a ON cr.Admin_ID = a.Admin_ID
            WHERE i.Item_ID = %s
        """, (item_id,))
        item = cursor.fetchone()
        if item:
            item["Date_Found"] = str(item["Date_Found"]) if item.get("Date_Found") else None
            item["Claim_Date"] = str(item["Claim_Date"]) if item.get("Claim_Date") else None
        cursor.close(); db.close()
        return jsonify(item) if item else (jsonify({"error": "Not found"}), 404)
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/items", methods=["POST"])
def add_item():
    data = request.json
    try:
        db = get_db(); cursor = db.cursor()
        # Auto-generate IDs
        cursor.execute("SELECT COALESCE(MAX(Item_ID),0)+1 FROM Item")
        item_id = cursor.fetchone()[0]
        cursor.execute("SELECT COALESCE(MAX(Finder_ID),0)+1 FROM Finder")
        finder_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO Finder (Finder_ID, Finder_Name, Finder_Phone, Finder_Email, Finder_Role)
            VALUES (%s,%s,%s,%s,%s)
        """, (finder_id, data["finder_name"], data["finder_phone"],
              data["finder_email"], data.get("finder_role","Student")))

        cursor.execute("""
            INSERT INTO Item (Item_ID, Item_Name, Category, Color, Date_Found, Finder_ID, Location_ID)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (item_id, data["item_name"], data["category"], data["color"],
              data["date_found"], finder_id, data["location_id"]))
        db.commit()
        cursor.close(); db.close()
        return jsonify({"message": "Item reported successfully", "item_id": item_id}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ── CLAIMS ─────────────────────────────────────────────────
@app.route("/api/claims", methods=["GET"])
def get_claims():
    status = request.args.get("status")
    try:
        db = get_db(); cursor = db.cursor(dictionary=True)
        query = """
            SELECT cr.Claim_ID, cr.Claim_Date, cr.Verification_Status,
                   i.Item_Name, i.Category, i.Color,
                   o.Owner_Name, o.Owner_Phone, o.Owner_Email, o.ID_Proof_Type,
                   a.Admin_Name, l.Location_Name
            FROM Claim_Request cr
            JOIN Item i ON cr.Item_ID = i.Item_ID
            JOIN Owner o ON cr.Owner_ID = o.Owner_ID
            JOIN Admin a ON cr.Admin_ID = a.Admin_ID
            JOIN Location l ON i.Location_ID = l.Location_ID
            WHERE 1=1
        """
        params = []
        if status:
            query += " AND cr.Verification_Status = %s"; params.append(status)
        query += " ORDER BY cr.Claim_Date DESC"
        cursor.execute(query, params)
        claims = cursor.fetchall()
        for c in claims:
            c["Claim_Date"] = str(c["Claim_Date"]) if c.get("Claim_Date") else None
        cursor.close(); db.close()
        return jsonify(claims)
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/claims", methods=["POST"])
def add_claim():
    data = request.json
    try:
        db = get_db(); cursor = db.cursor()
        cursor.execute("SELECT COALESCE(MAX(Claim_ID),0)+1 FROM Claim_Request")
        claim_id = cursor.fetchone()[0]
        cursor.execute("SELECT COALESCE(MAX(Owner_ID),0)+1 FROM Owner")
        owner_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO Owner (Owner_ID, Owner_Name, Owner_Phone, Owner_Email, ID_Proof_Type)
            VALUES (%s,%s,%s,%s,%s)
        """, (owner_id, data["owner_name"], data["owner_phone"],
              data["owner_email"], data["id_proof_type"]))

        cursor.execute("""
            INSERT INTO Claim_Request (Claim_ID, Claim_Date, Verification_Status, Owner_ID, Item_ID, Admin_ID)
            VALUES (%s, CURDATE(), 'Pending', %s, %s, %s)
        """, (claim_id, owner_id, data["item_id"], data.get("admin_id", 401)))
        db.commit()
        cursor.close(); db.close()
        return jsonify({"message": "Claim submitted successfully", "claim_id": claim_id}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/claims/<int:claim_id>/verify", methods=["PATCH"])
def verify_claim(claim_id):
    data = request.json
    status = data.get("status", "Verified")
    try:
        db = get_db(); cursor = db.cursor()
        cursor.execute("""
            UPDATE Claim_Request SET Verification_Status = %s WHERE Claim_ID = %s
        """, (status, claim_id))
        db.commit()
        cursor.close(); db.close()
        return jsonify({"message": f"Claim {status} successfully"})
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ── LOCATIONS ──────────────────────────────────────────────
@app.route("/api/locations", methods=["GET"])
def get_locations():
    try:
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Location ORDER BY Location_Name")
        locs = cursor.fetchall()
        cursor.close(); db.close()
        return jsonify(locs)
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ── STATS (for dashboard) ──────────────────────────────────
@app.route("/api/stats", methods=["GET"])
def get_stats():
    try:
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total FROM Item"); total = cursor.fetchone()["total"]
        cursor.execute("SELECT COUNT(*) AS c FROM Claim_Request WHERE Verification_Status='Verified'"); verified = cursor.fetchone()["c"]
        cursor.execute("SELECT COUNT(*) AS c FROM Claim_Request WHERE Verification_Status='Pending'"); pending = cursor.fetchone()["c"]
        cursor.execute("SELECT Category, COUNT(*) AS total FROM Item GROUP BY Category")
        by_cat = cursor.fetchall()
        cursor.execute("SELECT l.Location_Name, COUNT(i.Item_ID) AS total FROM Item i JOIN Location l ON i.Location_ID=l.Location_ID GROUP BY l.Location_Name")
        by_loc = cursor.fetchall()
        cursor.close(); db.close()
        return jsonify({"total_items": total, "verified_claims": verified,
                        "pending_claims": pending, "by_category": by_cat, "by_location": by_loc})
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ── FINDERS ────────────────────────────────────────────────
@app.route("/api/finders", methods=["GET"])
def get_finders():
    try:
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT f.*, COUNT(i.Item_ID) AS Items_Found
            FROM Finder f LEFT JOIN Item i ON f.Finder_ID=i.Finder_ID
            GROUP BY f.Finder_ID ORDER BY Items_Found DESC
        """)
        finders = cursor.fetchall()
        cursor.close(); db.close()
        return jsonify(finders)
    except Error as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
from flask import Flask, request, redirect, render_template_string
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId
 
app = Flask(__name__)
 
# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["smart_hostel_system"]
 
students = db["students"]
rooms = db["rooms"]
maintenance = db["maintenance"]
fees = db["fees"]
 
HTML = """
<!DOCTYPE html>
<html>
<head>
 <title>Smart Hostel Management System</title>
 <style>
   body { font-family: Arial; background: linear-gradient(to right,#0f2027,#203a43,#2c5364); color:white; margin:0; }
   .container { width:85%; margin:auto; text-align:center; }
   h1 { background:black; padding:15px; }
   form { background:rgba(255,255,255,0.1); padding:15px; margin:20px; border-radius:10px; }
   input,select,button { padding:10px; margin:5px; border:none; border-radius:5px; }
   button { background:green; color:white; cursor:pointer; }
   .card { background:rgba(255,255,255,0.1); padding:15px; margin:10px; border-radius:10px; }
   .stat { background:black; padding:10px; margin:10px; display:inline-block; border-radius:8px; }
 </style>
</head>
<body>
 <div class="container">
   <h1>Smart Hostel Management System</h1>
 
   <h2>Student Registration</h2>
   <form method="POST" action="/register">
     <input name="name" placeholder="Student Name" required>
     <input name="reg_no" placeholder="Register Number" required>
     <input name="course" placeholder="Course" required>
     <button>Register</button>
   </form>
 
   <h2>Room Allocation</h2>
   <form method="POST" action="/allocate">
     <input name="reg_no" placeholder="Register Number" required>
     <input name="room_no" placeholder="Room Number" required>
     <select name="room_type">
       <option>Single</option>
       <option>Double</option>
       <option>Triple</option>
     </select>
     <button>Allocate Room</button>
   </form>
 
   <h2>Maintenance Request</h2>
   <form method="POST" action="/maintenance">
     <input name="room_no" placeholder="Room Number" required>
     <input name="issue" placeholder="Issue Description" required>
     <select name="priority">
       <option>Low</option>
       <option>Medium</option>
       <option>High</option>
     </select>
     <button>Submit Request</button>
   </form>
 
   <h2>Fee Payment</h2>
   <form method="POST" action="/fee">
     <input name="reg_no" placeholder="Register Number" required>
     <input name="amount" placeholder="Amount" required>
     <select name="month">
       <option>January</option><option>February</option><option>March</option>
       <option>April</option><option>May</option><option>June</option>
       <option>July</option><option>August</option><option>September</option>
       <option>October</option><option>November</option><option>December</option>
     </select>
     <button>Pay Fee</button>
   </form>
 
   <h2>Hostel Occupancy Dashboard</h2>
   <div class="stat">Total Rooms: {{total_rooms}}</div>
   <div class="stat">Occupied: {{occupied}}</div>
   <div class="stat">Vacant: {{vacant}}</div>
   <div class="stat">Maintenance Pending: {{pending}}</div>
 
   <h2>Registered Students</h2>
   {% for student in student_list %}
   <div class="card">
     <p><b>Name:</b> {{student.name}}</p>
     <p><b>Reg No:</b> {{student.reg_no}}</p>
     <p><b>Room:</b> {{student.room_no}}</p>
     <p><b>Course:</b> {{student.course}}</p>
     <a href="/delete/{{student._id}}">Remove Student</a>
   </div>
   {% endfor %}
 </div>
</body>
</html>
"""
 
@app.route("/")
def home():
   student_list = list(students.find())
   total_rooms = rooms.count_documents({})
   occupied = rooms.count_documents({"status": "Occupied"})
   vacant = rooms.count_documents({"status": "Vacant"})
   pending = maintenance.count_documents({"status": "Pending"})
   return render_template_string(HTML, student_list=student_list,
       total_rooms=total_rooms, occupied=occupied, vacant=vacant, pending=pending)
 
@app.route("/register", methods=["POST"])
def register():
   students.insert_one({
       "name": request.form["name"],
       "reg_no": request.form["reg_no"],
       "course": request.form["course"],
       "room_no": None,
       "date": datetime.now().strftime("%Y-%m-%d")
   })
   return redirect("/")
 
@app.route("/allocate", methods=["POST"])
def allocate():
   rooms.update_one({"room_no": request.form["room_no"]},
       {"$set": {"status": "Occupied", "reg_no": request.form["reg_no"]}}, upsert=True)
   students.update_one({"reg_no": request.form["reg_no"]},
       {"$set": {"room_no": request.form["room_no"], "room_type": request.form["room_type"]}})
   return redirect("/")
 
@app.route("/maintenance", methods=["POST"])
def maintenance_request():
   maintenance.insert_one({
       "room_no": request.form["room_no"],
       "issue": request.form["issue"],
       "priority": request.form["priority"],
       "status": "Pending",
       "date": datetime.now().strftime("%Y-%m-%d")
   })
   return redirect("/")
 
@app.route("/fee", methods=["POST"])
def fee_payment():
   fees.insert_one({
       "reg_no": request.form["reg_no"],
       "amount": request.form["amount"],
       "month": request.form["month"],
       "paid_on": datetime.now().strftime("%Y-%m-%d")
   })
   return redirect("/")
 
@app.route("/delete/<id>")
def delete(id):
   students.delete_one({"_id": ObjectId(id)})
   return redirect("/")
 
if __name__ == "__main__":
   app.run(debug=True)

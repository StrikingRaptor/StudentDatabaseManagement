from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

def connect_db():
    db_path = os.path.join(os.path.dirname(__file__), "students.db")
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students(
            name TEXT, roll TEXT,
            m1 INTEGER, m2 INTEGER, m3 INTEGER, m4 INTEGER, m5 INTEGER,
            total INTEGER, avg REAL, grade TEXT
        )
    """)
    con.commit()
    return con

@app.route("/", methods=["GET", "POST"])
def index():
    con = connect_db()
    cur = con.cursor()
    
    message = ""
    
    # Handle all actions
    if request.method == "POST":
        action = request.form.get("action")
        
        if action == "add":
            name = request.form["name"]
            roll = request.form["roll"]
            marks = [int(request.form[f"m{i}"]) for i in range(1,6)]
            total = sum(marks)
            avg = total / 5
            grade = "A" if avg >= 90 else "B" if avg >= 75 else "C" if avg >= 60 else "D"
            
            cur.execute("INSERT INTO students VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (name, roll, *marks, total, avg, grade))
            con.commit()
            message = f"✅ {name} added successfully!"
        
        elif action == "edit":
            roll = request.form["edit_roll"]
            name = request.form["edit_name"]
            marks = [int(request.form[f"edit_m{i}"]) for i in range(1,6)]
            total = sum(marks)
            avg = total / 5
            grade = "A" if avg >= 90 else "B" if avg >= 75 else "C" if avg >= 60 else "D"
            
            cur.execute("""
                UPDATE students SET name=?, m1=?, m2=?, m3=?, m4=?, m5=?, total=?, avg=?, grade=? 
                WHERE roll=?
            """, (name, *marks, total, avg, grade, roll))
            con.commit()
            message = f"✅ {name} updated successfully!"
        
        elif action == "delete":
            roll = request.form["delete_roll"]
            cur.execute("SELECT name FROM students WHERE roll=?", (roll,))
            name_result = cur.fetchone()
            cur.execute("DELETE FROM students WHERE roll=?", (roll,))
            con.commit()
            message = f"✅ {name_result[0] if name_result else 'Student'} deleted!"
    
    # Search functionality
    search_query = request.form.get("search", "")
    if search_query:
        cur.execute("SELECT * FROM students WHERE name LIKE ? OR roll LIKE ? ORDER BY total DESC", 
                   (f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM students ORDER BY total DESC")
    students = cur.fetchall()
    
    # FIXED Subject toppers - using column names instead of numbers
    subjects = ["m1", "m2", "m3", "m4", "m5"]
    subject_names = ["English", "Physics", "Chemistry", "Maths", "Computer"]
    toppers = {}
    for i, (col, name) in enumerate(zip(subjects, subject_names)):
        cur.execute(f"SELECT name FROM students ORDER BY {col} DESC LIMIT 1")
        topper = cur.fetchone()
        toppers[name] = topper[0] if topper else "None"
    
    # Overall topper
    cur.execute("SELECT name, roll, total FROM students ORDER BY total DESC LIMIT 1")
    overall_topper = cur.fetchone()
    
    con.close()
    return render_template("index.html", 
                         students=students, 
                         search_query=search_query,
                         toppers=toppers,
                         overall_topper=overall_topper,
                         message=message)

if __name__ == "__main__":
    app.run(debug=True)

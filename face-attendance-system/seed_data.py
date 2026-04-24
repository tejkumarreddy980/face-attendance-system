import sqlite3
import random
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), 'attendance.db')

def seed():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Define some names for seeding
    names = [
        "James Smith", "Michael Brown", "Robert Jones", "Maria Garcia", "David Miller",
        "Linda Davis", "Richard Wilson", "Patricia Taylor", "Joseph Anderson", "Susan Thomas",
        "Christopher Jackson", "Barbara White", "Daniel Harris", "Jessica Martin", "Matthew Thompson",
        "Margaret Moore", "Anthony Young", "Elizabeth Allen", "Mark Wright", "Dorothy Scott",
        "Donald King", "Nancy Adams", "Paul Baker", "Betty Hall", "George Gonzales",
        "Helen Nelson", "Steven Carter", "Sandra Mitchell", "Kenneth Perez", "Donna Roberts",
        "Joshua Turner", "Carol Phillips", "Kevin Campbell", "Michelle Parker", "Brian Evans",
        "Laura Edwards", "Edward Collins", "Sarah Stewart", "Ronald Sanchez", "Kimberly Morris",
        "Timothy Rogers", "Deborah Reed", "Jason Cook", "Karen Morgan", "Jeffrey Bell",
        "Emily Murphy", "Ryan Bailey", "Ashley Rivera", "Jacob Cooper", "Nicole Richardson"
    ]

    depts = ["IT", "HR", "Engineering", "Security", "Marketing", "Sales"]

    # Clear existing data to avoid duplicates for fresh seed
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM attendance")

    # Seed 50 Users
    students = []
    for i in range(1, 51):
        user_id = f"AGENT_{100 + i}"
        name = names[i-1]
        dept = random.choice(depts)
        email = f"{name.lower().replace(' ', '.')}@agent-ai.com"
        phone = f"+1-{random.randint(100,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}"
        
        cursor.execute('''
            INSERT INTO users (user_id, full_name, department, email, phone, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, name, dept, email, phone, 'active'))
        students.append((user_id, name, dept))

    # Seed Attendance for the last 7 days
    today = datetime.now()
    for d in range(7):
        date_str = (today - timedelta(days=d)).strftime('%Y-%m-%d')
        for user_id, name, dept in students:
            # Randomly mark present (85% chance)
            if random.random() < 0.85:
                # Random time between 8:30 AM and 9:30 AM
                hour = 8 + (1 if random.random() > 0.7 else 0)
                minute = random.randint(0, 59) if hour == 9 else random.randint(30, 59)
                time_str = f"{hour:02}:{minute:02}:{random.randint(0,59):02}"
                timestamp = f"{date_str} {time_str}"
                confidence = round(random.uniform(85, 99.8), 2)
                
                cursor.execute('''
                    INSERT INTO attendance (user_id, full_name, department, date, time, timestamp, confidence, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, name, dept, date_str, time_str, timestamp, confidence, 'Present'))

    conn.commit()
    conn.close()
    print("Successfully seeded 50 students and 7 days of attendance records.")

if __name__ == "__main__":
    seed()

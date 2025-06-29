import tkinter as tk
from tkinter import messagebox, simpledialog
import requests
import pandas as pd
import os
import re

SYMPTOM_FILE = "disease-prediction-service/data/Symptom-severity.csv"
if not os.path.exists(SYMPTOM_FILE):
    messagebox.showerror("File Error", "Symptom-severity.csv not found!")
    exit()

symptom_df = pd.read_csv(SYMPTOM_FILE)
SYMPTOMS = sorted(symptom_df["Symptom"].str.strip().str.lower().str.replace(" ", "_").unique().tolist())

# Global session vars
access_token = None
current_user = None

def login_or_signup(mode="login"):
    global access_token, current_user

    if mode == "signup":
        username = simpledialog.askstring("Signup", "👤 Choose a username:")
        email = simpledialog.askstring("Signup", "📧 Enter your email:")
        fullname = simpledialog.askstring("Signup", "📝 Full name:")
        password = simpledialog.askstring("Signup", "🔒 Choose a password:", show="*")

        if not all([username, email, fullname, password]):
            messagebox.showerror("Error", "All fields are required.")
            return
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messagebox.showerror("Error", "Invalid email address.")
            return

        res = requests.post("http://localhost:8002/signup", json={
            "username": username,
            "email": email,
            "fullname": fullname,
            "password": password
        })

        if res.status_code == 200:
            messagebox.showinfo("Success", "✅ Signup successful! Please log in.")
        else:
            messagebox.showerror("Signup Failed", res.json()["detail"])
        return

    # LOGIN
    username = simpledialog.askstring("Login", "👤 Enter your username:")
    password = simpledialog.askstring("Login", "🔒 Enter your password:", show="*")

    if not username or not password:
        messagebox.showerror("Error", "Username and password required.")
        return

    res = requests.post("http://localhost:8002/login", data={
        "username": username,
        "password": password
    }, headers={"Content-Type": "application/x-www-form-urlencoded"})

    if res.status_code == 200:
        access_token = res.json()["access_token"]
        current_user = username
        user_label.config(text=f"🔐 Logged in as: {current_user}")
        predict_btn.config(state="normal")
        history_btn.config(state="normal")
        login_btn.config(state="disabled")
        signup_btn.config(state="disabled")
        logout_btn.config(state="normal")
        messagebox.showinfo("Login", "✅ Login successful!")
    else:
        messagebox.showerror("Login Failed", res.json()["detail"])

def predict_disease():
    selected = symptom_listbox.curselection()
    if not selected:
        messagebox.showerror("Error", "Please select at least one symptom.")
        return

    symptoms = [SYMPTOMS[i] for i in selected]

    try:
        res = requests.post("http://localhost:8000/predict", json={"symptoms": symptoms},
                            headers={"Authorization": f"Bearer {access_token}"})

        if res.status_code == 200:
            data = res.json()
            disease = data["disease"]
            description = data["description"]
            precautions = data["precautions"]
            drugs = data["drugs"]

            precautions_str = "\n- " + "\n- ".join(precautions)
            drugs_str = "\n- " + "\n- ".join(drugs)

            result = f"""🧠 Disease: {disease}
📖 Description: {description}

🩺 Precautions:{precautions_str}

💊 Recommended Drugs:{drugs_str}
"""
            output_text.set(result)
        else:
            output_text.set(f"❌ Error: {res.status_code} - {res.json()['detail']}")
    except Exception as e:
        output_text.set(f"❌ Request Failed:\n{str(e)}")

def view_history():
    if not current_user or not access_token:
        messagebox.showerror("Login Required", "Please log in to view your history.")
        return

    try:
        res = requests.get("http://localhost:8000/my-history",
                           headers={"Authorization": f"Bearer {access_token}"})
        if res.status_code == 200:
            data = res.json()
            records = data.get("history", [])
            if not records:
                messagebox.showinfo("History", "No history found.")
                return

            top = tk.Toplevel(root)
            top.title("📜 Prediction History")
            top.geometry("600x400")

            text = tk.Text(top, wrap="word")
            text.pack(expand=True, fill="both")

            for record in records:
                text.insert("end", record + "\n" + "-" * 50 + "\n")
        else:
            messagebox.showerror("Error", f"Failed to fetch history: {res.text}")

    except Exception as e:
        messagebox.showerror("Error", str(e))

def logout_user():
    global access_token, current_user
    access_token = None
    current_user = None
    user_label.config(text="🔒 Not logged in")
    output_text.set("")
    predict_btn.config(state="disabled")
    history_btn.config(state="disabled")
    login_btn.config(state="normal")
    signup_btn.config(state="normal")
    logout_btn.config(state="disabled")
    symptom_listbox.selection_clear(0, "end")
    messagebox.showinfo("Logout", "🔓 You have been logged out.")

# GUI Setup
root = tk.Tk()
root.title("🧠 Disease Predictor + Auth")
root.geometry("850x700")

tk.Label(root, text="Select Symptoms (Ctrl+Click for multiple):", font=("Arial", 12)).pack(pady=10)
symptom_listbox = tk.Listbox(root, selectmode="multiple", width=80, height=14)
for symptom in SYMPTOMS:
    symptom_listbox.insert("end", symptom)
symptom_listbox.pack()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

login_btn = tk.Button(btn_frame, text="🔐 Login", command=lambda: login_or_signup("login"))
login_btn.pack(side="left", padx=5)

signup_btn = tk.Button(btn_frame, text="📝 Signup", command=lambda: login_or_signup("signup"))
signup_btn.pack(side="left", padx=5)

predict_btn = tk.Button(btn_frame, text="✅ Predict", command=predict_disease, bg="green", fg="white", state="disabled")
predict_btn.pack(side="left", padx=10)

history_btn = tk.Button(btn_frame, text="📜 My History", command=view_history, state="disabled")
history_btn.pack(side="left", padx=10)

logout_btn = tk.Button(btn_frame, text="🔓 Logout", command=logout_user, state="disabled", bg="#f77")
logout_btn.pack(side="left", padx=10)

user_label = tk.Label(root, text="🔒 Not logged in", font=("Arial", 10, "italic"))
user_label.pack(pady=5)

output_text = tk.StringVar()
tk.Label(root, textvariable=output_text, wraplength=800, justify="left", font=("Arial", 11), bg="#eef", anchor="w").pack(padx=10, pady=10, fill="both", expand=True)

root.mainloop()

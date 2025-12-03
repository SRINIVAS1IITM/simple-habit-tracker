# Simple Habit Tracker (No extra install needed!)
# Python 3.x, Tkinter GUI + JSON storage

import tkinter as tk
from tkinter import messagebox
import json
import os

# ------------------ Data Handling ------------------
DATA_FILE = "habits.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    else:
        return []

def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file)

# ------------------ Core Functions ------------------
def add_habit():
    habit = habit_entry.get().strip()
    if habit == "":
        messagebox.showwarning("Warning", "Enter a habit")
        return
    data = load_data()
    # Check duplicate
    for h in data:
        if h["name"].lower() == habit.lower():
            messagebox.showinfo("Info", "Habit already exists")
            return
    data.append({"name": habit, "completed": 0})
    save_data(data)
    habit_entry.delete(0, tk.END)
    update_habit_list()

def mark_completed():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Warning", "Select a habit")
        return
    index = selection[0]
    data = load_data()
    data[index]["completed"] += 1
    save_data(data)
    update_habit_list()

def delete_habit():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Warning", "Select a habit")
        return
    index = selection[0]
    data = load_data()
    del data[index]
    save_data(data)
    update_habit_list()

# ------------------ GUI Setup ------------------
root = tk.Tk()
root.title("My Simple Tracker")
root.geometry("400x400")

# Heading
heading = tk.Label(root, text="My Habit Tracker", font=("Helvetica", 16, "bold"))
heading.pack(pady=10)

# Habit Entry
habit_entry = tk.Entry(root, width=30)
habit_entry.pack(pady=5)

add_button = tk.Button(root, text="Add Habit", width=15, command=add_habit, bg="lightgreen")
add_button.pack(pady=5)

# Habit Listbox
listbox = tk.Listbox(root, width=40, height=10)
listbox.pack(pady=10)

# Action Buttons
complete_button = tk.Button(root, text="Mark Completed (+1)", width=20, command=mark_completed)
complete_button.pack(pady=2)

delete_button = tk.Button(root, text="Delete Habit", width=20, command=delete_habit, bg="#ffcccc")
delete_button.pack(pady=2)

# ------------------ Update Listbox ------------------
def update_habit_list():
    listbox.delete(0, tk.END)
    data = load_data()
    for h in data:
        listbox.insert(tk.END, f"{h['name']} - Streaks: {h['completed']}")

update_habit_list()

# ------------------ Run App ------------------
root.mainloop()



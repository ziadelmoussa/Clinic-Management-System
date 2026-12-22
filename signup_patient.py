import tkinter as tk
from tkinter import messagebox
from db_config import connect_db, hash_password

# === Styling ===
BG_COLOR = "#fcefee"
CARD_COLOR = "#ffffff"
BTN_PRIMARY = "#d32f2f"
TEXT_COLOR = "#2c3e50"
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 14, "bold")

def run():
    def register_patient():
        name = entry_name.get().strip()
        gender = gender_var.get()
        dob = entry_dob.get().strip()
        phone = entry_phone.get().strip()
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not all([name, gender, dob, phone, username, password]):
            messagebox.showwarning("Missing Fields", "Please fill in all fields.")
            return

        if len(password) < 6:
            messagebox.showwarning("Weak Password", "Password must be at least 6 characters.")
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM users WHERE username = %s", (username,))
            if cursor.fetchone()[0] > 0:
                messagebox.showerror("Error", "Username already exists.")
                return

            hashed = hash_password(password)

            cursor.execute("""
                INSERT INTO users (username, password, role)
                VALUES (%s, %s, 'patient')
            """, (username, hashed))

            user_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO patients (user_id, name, gender, dob, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, name, gender, dob, phone))

            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Account created successfully.")
            window.destroy()

        except Exception as e:
            messagebox.showerror("Database Error", f"Something went wrong:\n{e}")

    # === GUI ===
    window = tk.Toplevel()
    window.title("Patient Sign Up")
    window.geometry("450x600")
    window.configure(bg=BG_COLOR)
    window.resizable(False, False)

    card = tk.Frame(window, bg=CARD_COLOR, bd=1, relief="ridge",
                    highlightbackground=BTN_PRIMARY, highlightthickness=1.5)
    card.place(relx=0.5, rely=0.5, anchor="center", width=380, height=530)

    tk.Label(card, text="Create Patient Account", font=FONT_TITLE,
             bg=CARD_COLOR, fg=TEXT_COLOR).pack(pady=(20, 10))

    def lbl(text):
        return tk.Label(card, text=text, font=FONT_MAIN, bg=CARD_COLOR, anchor="w", fg=TEXT_COLOR)

    lbl("Name").pack(fill="x", padx=30, pady=(5, 0))
    entry_name = tk.Entry(card, font=FONT_MAIN, relief="solid", bd=1)
    entry_name.pack(fill="x", padx=30, ipady=4)

    lbl("Gender").pack(fill="x", padx=30, pady=(10, 0))
    gender_var = tk.StringVar(value="Male")
    gender_menu = tk.OptionMenu(card, gender_var, "Male", "Female")
    gender_menu.config(font=FONT_MAIN, bg="white")
    gender_menu.pack(fill="x", padx=30)

    lbl("Date of Birth (YYYY-MM-DD)").pack(fill="x", padx=30, pady=(10, 0))
    entry_dob = tk.Entry(card, font=FONT_MAIN, relief="solid", bd=1)
    entry_dob.pack(fill="x", padx=30, ipady=4)

    lbl("Phone").pack(fill="x", padx=30, pady=(10, 0))
    entry_phone = tk.Entry(card, font=FONT_MAIN, relief="solid", bd=1)
    entry_phone.pack(fill="x", padx=30, ipady=4)

    lbl("Username").pack(fill="x", padx=30, pady=(10, 0))
    entry_username = tk.Entry(card, font=FONT_MAIN, relief="solid", bd=1)
    entry_username.pack(fill="x", padx=30, ipady=4)

    lbl("Password").pack(fill="x", padx=30, pady=(10, 0))
    entry_password = tk.Entry(card, show="*", font=FONT_MAIN, relief="solid", bd=1)
    entry_password.pack(fill="x", padx=30, ipady=4)

    # ✅ Now this button WILL be visible!
    tk.Button(card, text="Register", command=register_patient,
              bg=BTN_PRIMARY, fg="white", font=FONT_MAIN,
              activebackground="#b71c1c", cursor="hand2").pack(pady=(20, 10), ipadx=10, ipady=6)

    # Footer
    tk.Label(window, text="© 2025 Final Project", font=("Segoe UI", 9),
             bg=BG_COLOR, fg="#888").pack(side="bottom", pady=10)

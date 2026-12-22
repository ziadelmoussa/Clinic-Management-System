import tkinter as tk
from tkinter import messagebox
from db_config import connect_db, hash_password
import signup_patient

# === Styling ===
BG_COLOR = "#fcefee"
CARD_COLOR = "#ffffff"
BTN_PRIMARY = "#d32f2f"
BTN_SECONDARY = "#607d8b"
TEXT_COLOR = "#2c3e50"
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 16, "bold")

def run():
    def login():
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Info", "Please enter both username and password.")
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT user_id, role, password FROM users WHERE username = %s", (username,))
            result = cursor.fetchone()
            conn.close()

            if result:
                user_id, role, stored_hash = result
                if hash_password(password) == stored_hash:
                    window.destroy()
                    if role == 'admin':
                        import admin_dashboard
                        admin_dashboard.run(user_id)
                    elif role == 'doctor':
                        import doctor_dashboard
                        doctor_dashboard.run(user_id)
                    elif role == 'patient':
                        import patient_dashboard
                        patient_dashboard.run(user_id)
                    else:
                        messagebox.showerror("Error", "Unknown role.")
                else:
                    messagebox.showerror("Login Failed", "Incorrect password.")
            else:
                messagebox.showerror("Login Failed", "User not found.")

        except Exception as e:
            messagebox.showerror("Database Error", f"An error occurred:\n{e}")

    # === GUI ===
    window = tk.Tk()
    window.title("Clinic Login")
    window.geometry("420x420")
    window.configure(bg=BG_COLOR)
    window.resizable(False, False)

    # Header banner
    header = tk.Frame(window, bg=BTN_PRIMARY, height=80)
    header.pack(fill="x")
    tk.Label(header, text="Clinic Management System", bg=BTN_PRIMARY, fg="white",
             font=("Segoe UI", 14, "bold")).place(relx=0.5, rely=0.5, anchor="center")

    # Card container (slightly taller to fit both buttons!)
    card = tk.Frame(window, bg=CARD_COLOR, bd=1, relief="ridge", highlightbackground="#d32f2f", highlightthickness=1.5)
    card.place(relx=0.5, rely=0.53, anchor="center", width=340, height=320)

    tk.Label(card, text="Login", font=FONT_TITLE, bg=CARD_COLOR, fg=TEXT_COLOR).pack(pady=(20, 10))

    tk.Label(card, text="Username", font=FONT_MAIN, bg=CARD_COLOR, anchor="w").pack(fill="x", padx=30)
    entry_username = tk.Entry(card, font=FONT_MAIN, relief="solid", bd=1)
    entry_username.pack(padx=30, pady=(0, 10), fill="x", ipady=5)

    tk.Label(card, text="Password", font=FONT_MAIN, bg=CARD_COLOR, anchor="w").pack(fill="x", padx=30)
    entry_password = tk.Entry(card, show="*", font=FONT_MAIN, relief="solid", bd=1)
    entry_password.pack(padx=30, pady=(0, 15), fill="x", ipady=5)

    tk.Button(card, text="Login", command=login,
              bg=BTN_PRIMARY, fg="white", font=FONT_MAIN,
              activebackground="#b71c1c", cursor="hand2").pack(pady=(0, 10), ipadx=10, ipady=5)

    tk.Button(card, text="Create Patient Account", command=signup_patient.run,
              bg=BTN_SECONDARY, fg="white", font=FONT_MAIN,
              activebackground="#455a64", cursor="hand2").pack(pady=(0, 15), ipadx=10, ipady=5)

    # Footer
    tk.Label(window, text="© 2025 Final Project", font=("Segoe UI", 9), bg=BG_COLOR, fg="#888").pack(side="bottom", pady=10)

    window.mainloop()

if __name__ == '__main__':
    run()



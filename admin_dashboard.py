import tkinter as tk
from tkinter import messagebox, simpledialog
from db_config import connect_db, hash_password
import login

# === Styling ===
BG_COLOR = "#fcefee"
CARD_COLOR = "#ffffff"
BTN_PRIMARY = "#d32f2f"
BTN_SUCCESS = "#43a047"
BTN_DANGER = "#e53935"
BTN_NEUTRAL = "#90a4ae"
TEXT_COLOR = "#2c3e50"
FONT_MAIN = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 11, "bold")


def run(admin_user_id):
    def register_doctor():
        name = entry_name.get().strip()
        specialty = entry_specialty.get().strip()
        phone = entry_phone.get().strip()
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not all([name, specialty, phone, username, password]):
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

            hashed_pass = hash_password(password)

            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, 'doctor')", (username, hashed_pass))
            user_id = cursor.lastrowid

            cursor.execute("INSERT INTO doctors (user_id, name, specialty, phone) VALUES (%s, %s, %s, %s)",
                           (user_id, name, specialty, phone))

            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Doctor account created.")
            register_win.destroy()
            refresh_users()
        except Exception as e:
            messagebox.showerror("Database Error", f"Something went wrong:\n{e}")

    def open_register_form():
        global entry_name, entry_specialty, entry_phone, entry_username, entry_password, register_win

        register_win = tk.Toplevel()
        register_win.title("Add Doctor")
        register_win.geometry("420x480")
        register_win.configure(bg=BG_COLOR)
        register_win.resizable(False, False)

        tk.Label(register_win, text="Register New Doctor", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg=BTN_PRIMARY).pack(pady=(20, 10))

        form_frame = tk.Frame(register_win, bg=BG_COLOR)
        form_frame.pack(pady=10, padx=30, fill="x")

        def create_field(label_text, var_name, is_password=False):
            tk.Label(form_frame, text=label_text, font=FONT_MAIN, bg=BG_COLOR, anchor="w").pack(fill="x", pady=(8, 0))
            entry = tk.Entry(form_frame, show="*" if is_password else None, font=FONT_MAIN, relief="solid", bd=1)
            entry.pack(fill="x", ipady=6)
            globals()[f"entry_{var_name}"] = entry

        create_field("Doctor Name", "name")
        create_field("Specialty", "specialty")
        create_field("Phone", "phone")
        create_field("Username", "username")
        create_field("Password", "password", is_password=True)

        btn_frame = tk.Frame(register_win, bg=BG_COLOR)
        btn_frame.pack(pady=25)
        tk.Button(btn_frame, text="Create Doctor", command=register_doctor,
                  bg=BTN_SUCCESS, fg="white", font=FONT_MAIN, activebackground="#2e7d32",
                  cursor="hand2", width=25, height=2).pack()

    def change_admin_password():
        def apply_change():
            new_pass = entry_new.get().strip()
            confirm_pass = entry_confirm.get().strip()

            if new_pass != confirm_pass:
                messagebox.showerror("Mismatch", "Passwords do not match.")
                return
            if len(new_pass) < 6:
                messagebox.showwarning("Weak Password", "Password must be at least 6 characters.")
                return
            try:
                conn = connect_db()
                cursor = conn.cursor()
                hashed = hash_password(new_pass)
                cursor.execute("UPDATE users SET password = %s WHERE user_id = %s", (hashed, admin_user_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Your password has been updated.")
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not change password:\n{e}")

        popup = tk.Toplevel()
        popup.title("Change Password")
        popup.geometry("370x260")
        popup.configure(bg=BG_COLOR)
        popup.resizable(False, False)

        tk.Label(popup, text="Change Password", font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=(20, 10))

        form_frame = tk.Frame(popup, bg=BG_COLOR)
        form_frame.pack(padx=30, fill="x")

        tk.Label(form_frame, text="New Password", font=FONT_MAIN, bg=BG_COLOR).pack(anchor="w")
        entry_new = tk.Entry(form_frame, show="*", font=FONT_MAIN)
        entry_new.pack(fill="x", ipady=6, pady=(0, 10))

        tk.Label(form_frame, text="Confirm Password", font=FONT_MAIN, bg=BG_COLOR).pack(anchor="w")
        entry_confirm = tk.Entry(form_frame, show="*", font=FONT_MAIN)
        entry_confirm.pack(fill="x", ipady=6)

        tk.Frame(popup, bg=BG_COLOR, height=10).pack()  # Spacer

        tk.Button(popup, text="Apply", command=apply_change,
                  bg=BTN_PRIMARY, fg="white", font=FONT_MAIN, cursor="hand2",
                  width=25).pack(pady=(10, 15), ipadx=4, ipady=8)


    def reset_password(user_id):
        confirm = messagebox.askyesno("Confirm", "Reset this user's password to '123456'?")
        if confirm:
            try:
                conn = connect_db()
                cursor = conn.cursor()
                new_hashed = hash_password("123456")
                cursor.execute("UPDATE users SET password = %s WHERE user_id = %s", (new_hashed, user_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Password reset to '123456'.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not reset password:\n{e}")

    def delete_user(user_id):
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this user?")
        if confirm:
            try:
                conn = connect_db()
                cursor = conn.cursor()

                cursor.execute("""DELETE mr FROM medical_records mr
                                  JOIN appointments a ON mr.appointment_id = a.appointment_id
                                  JOIN patients p ON a.patient_id = p.patient_id
                                  WHERE p.user_id = %s""", (user_id,))
                cursor.execute("""DELETE a FROM appointments a
                                  JOIN patients p ON a.patient_id = p.patient_id
                                  WHERE p.user_id = %s""", (user_id,))
                cursor.execute("""DELETE a FROM appointments a
                                  JOIN doctors d ON a.doctor_id = d.doctor_id
                                  WHERE d.user_id = %s""", (user_id,))
                cursor.execute("DELETE FROM patients WHERE user_id = %s", (user_id,))
                cursor.execute("DELETE FROM doctors WHERE user_id = %s", (user_id,))
                cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))

                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "User deleted.")
                refresh_users()
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete user:\n{e}")

    def refresh_users():
        for widget in user_frame.winfo_children():
            widget.destroy()

        selected_role = role_filter.get()
        query = "SELECT user_id, username, role, created_at FROM users"
        params = ()
        if selected_role != "All":
            query += " WHERE role = %s"
            params = (selected_role,)
        query += " ORDER BY created_at DESC"

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(query, params)
            users = cursor.fetchall()
            conn.close()

            for user_id, username, role, created_at in users:
                card = tk.Frame(user_frame, bg=CARD_COLOR, bd=1, relief="ridge",
                                highlightbackground=BTN_PRIMARY, highlightthickness=1)
                card.pack(fill="x", padx=15, pady=6)

                tk.Label(card, text=f"{username} ({role}) - {created_at}", font=FONT_MAIN,
                         bg=CARD_COLOR, fg=TEXT_COLOR, anchor="w").pack(padx=10, pady=4, anchor="w")

                btn_row = tk.Frame(card, bg=CARD_COLOR)
                btn_row.pack(pady=5, padx=10, anchor="w")

                tk.Button(btn_row, text="Reset Password", command=lambda uid=user_id: reset_password(uid),
                          bg=BTN_PRIMARY, fg="white", font=FONT_MAIN, cursor="hand2").pack(side="left", padx=5)
                tk.Button(btn_row, text="Delete", command=lambda uid=user_id: delete_user(uid),
                          bg=BTN_DANGER, fg="white", font=FONT_MAIN, cursor="hand2").pack(side="left", padx=5)

        except Exception as e:
            messagebox.showerror("Error", f"Could not load users:\n{e}")

    def load_stats():
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'doctor'")
            num_doctors = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'patient'")
            num_patients = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE DATE(appointment_date) = CURDATE()")
            todays_appointments = cursor.fetchone()[0]
            conn.close()

            stats_text.set(
                f"Total Users: {total_users}   Doctors: {num_doctors}   "
                f"Patients: {num_patients}   Today's Appointments: {todays_appointments}"
            )
        except Exception:
            stats_text.set("Error loading stats.")

    window = tk.Tk()
    window.title("Admin Dashboard")
    window.geometry("760x580")
    window.configure(bg=BG_COLOR)

    tk.Label(window, text="Admin Dashboard", font=("Segoe UI", 16, "bold"), bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=10)
    stats_text = tk.StringVar()
    tk.Label(window, textvariable=stats_text, bg=BG_COLOR, fg=TEXT_COLOR, font=FONT_MAIN).pack()
    load_stats()

    top_btns = tk.Frame(window, bg=BG_COLOR)
    top_btns.pack(pady=10)
    tk.Button(top_btns, text="Add Doctor", command=open_register_form,
              bg=BTN_SUCCESS, fg="white", font=FONT_MAIN, cursor="hand2", width=15).pack(side="left", padx=10)
    tk.Button(top_btns, text="Change My Password", command=change_admin_password,
              bg=BTN_NEUTRAL, fg="black", font=FONT_MAIN, cursor="hand2", width=20).pack(side="left", padx=10)

    filter_frame = tk.Frame(window, bg=BG_COLOR)
    filter_frame.pack(pady=5)
    tk.Label(filter_frame, text="Filter by Role:", bg=BG_COLOR, font=FONT_MAIN).pack(side="left")
    role_filter = tk.StringVar(value="All")
    tk.OptionMenu(filter_frame, role_filter, "All", "admin", "doctor", "patient", command=lambda _: refresh_users()).pack(side="left", padx=5)

    canvas = tk.Canvas(window, bg=BG_COLOR, highlightthickness=0)
    scrollbar = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
    user_frame = tk.Frame(canvas, bg=BG_COLOR)

    user_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=user_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
    scrollbar.pack(side="right", fill="y")

    refresh_users()

    tk.Button(window, text="Logout", command=lambda: [window.destroy(), login.run()],
              bg=BTN_DANGER, fg="white", font=FONT_MAIN, width=10, cursor="hand2").pack(pady=10)

    window.mainloop()

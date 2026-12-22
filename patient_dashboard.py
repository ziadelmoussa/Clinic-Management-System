import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry
from db_config import connect_db, hash_password
from datetime import datetime
import login

# Theme colors
BG_COLOR = "#fcefee"
CARD_COLOR = "#ffffff"
BTN_PRIMARY = "#d32f2f"
BTN_SUCCESS = "#43a047"
BTN_NEUTRAL = "#607d8b"
TEXT_COLOR = "#2c3e50"
FONT_MAIN = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 11, "bold")

def run(user_id):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.name, p.patient_id
            FROM patients p
            JOIN users u ON p.user_id = u.user_id
            WHERE u.user_id = %s
        """, (user_id,))
        data = cursor.fetchone()
        conn.close()

        if not data:
            messagebox.showerror("Error", "Patient not found.")
            return

        patient_name, patient_id = data

        def refresh_dashboard():
            window.destroy()
            run(user_id)

        def change_password():
            pw_win = tk.Toplevel()
            pw_win.title("Change Password")
            pw_win.geometry("340x290")
            pw_win.configure(bg=BG_COLOR)

            def lbl(master, text): return tk.Label(master, text=text, font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_COLOR)
            lbl(pw_win, "Current Password").pack(pady=(10, 3))
            entry_old = tk.Entry(pw_win, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_old.pack(padx=20, pady=(0, 10), fill="x", ipady=4)

            lbl(pw_win, "New Password").pack(pady=(0, 3))
            entry_new = tk.Entry(pw_win, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_new.pack(padx=20, pady=(0, 10), fill="x", ipady=4)

            lbl(pw_win, "Confirm New Password").pack(pady=(0, 3))
            entry_confirm = tk.Entry(pw_win, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_confirm.pack(padx=20, pady=(0, 10), fill="x", ipady=4)

            def submit_password():
                old = entry_old.get().strip()
                new = entry_new.get().strip()
                confirm = entry_confirm.get().strip()
                if not all([old, new, confirm]):
                    messagebox.showwarning("Missing", "All fields are required.")
                    return
                if new != confirm:
                    messagebox.showerror("Mismatch", "New passwords do not match.")
                    return
                if len(new) < 6:
                    messagebox.showwarning("Weak", "New password must be at least 6 characters.")
                    return
                try:
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("SELECT password FROM users WHERE user_id = %s", (user_id,))
                    current_hashed = cursor.fetchone()[0]
                    if hash_password(old) != current_hashed:
                        messagebox.showerror("Error", "Current password is incorrect.")
                        return
                    new_hashed = hash_password(new)
                    cursor.execute("UPDATE users SET password = %s WHERE user_id = %s", (new_hashed, user_id))
                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Success", "Password changed successfully.")
                    pw_win.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"Could not update password:\n{e}")

            tk.Button(pw_win, text="Update Password", command=submit_password,
                      bg=BTN_SUCCESS, fg="white", font=FONT_MAIN, width=22).pack(pady=10)

        def load_appointments():
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT a.appointment_id, a.appointment_date, d.name, a.status
                    FROM appointments a
                    JOIN doctors d ON a.doctor_id = d.doctor_id
                    WHERE a.patient_id = %s AND a.status = 'Scheduled'
                    ORDER BY a.appointment_date
                """, (patient_id,))
                appointments = cursor.fetchall()
                conn.close()

                if appointments:
                    for appt_id, appt_date, doctor_name, status in appointments:
                        card = tk.Frame(scrollable_frame, bg=CARD_COLOR, bd=1, relief="ridge")
                        card.pack(padx=15, pady=8, fill="x")

                        tk.Label(card, text=f"{appt_date} | Dr. {doctor_name} | {status}",
                                 font=FONT_MAIN, bg=CARD_COLOR, fg=TEXT_COLOR, anchor="w").pack(
                                     side="left", padx=10, pady=6, expand=True)

                        tk.Button(card, text="Cancel", command=lambda a=appt_id: cancel_appointment(a),
                                  bg=BTN_PRIMARY, fg="white", font=FONT_MAIN, width=10).pack(
                                     side="right", padx=10, pady=6)
                else:
                    tk.Label(scrollable_frame, text="No appointments found.",
                             font=FONT_MAIN, bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=10)
            except Exception as e:
                messagebox.showerror("Error", f"Something went wrong:\n{e}")

        def cancel_appointment(appointment_id):
            if messagebox.askyesno("Confirm", "Cancel this appointment?"):
                try:
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("UPDATE appointments SET status = 'Cancelled' WHERE appointment_id = %s", (appointment_id,))
                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Success", "Appointment cancelled.")
                    refresh_dashboard()
                except Exception as e:
                    messagebox.showerror("Error", f"Could not cancel:\n{e}")

        def make_appointment():
            appt_win = tk.Toplevel()
            appt_win.title("Make Appointment")
            appt_win.geometry("380x400")
            appt_win.configure(bg=BG_COLOR)

            # --- Card Frame ---
            card = tk.Frame(appt_win, bg=CARD_COLOR, bd=1, relief="ridge", highlightbackground=BTN_PRIMARY, highlightthickness=1.5)
            card.place(relx=0.5, rely=0.5, anchor="center", width=330, height=330)

            def lbl(master, text): return tk.Label(master, text=text, bg=CARD_COLOR, font=FONT_BOLD, fg=TEXT_COLOR)

            lbl(card, "Select Doctor").pack(pady=(20, 3))
            doctor_var = tk.StringVar(card)
            doctor_dropdown = tk.OptionMenu(card, doctor_var, "")
            doctor_dropdown.config(width=25, font=FONT_MAIN, bg="white", relief="solid", bd=1)
            doctor_dropdown.pack()

            lbl(card, "Select Date").pack(pady=(15, 3))
            date_entry = DateEntry(card, date_pattern="yyyy-mm-dd", mindate=datetime.now().date(),
                                   background=BTN_PRIMARY, foreground="white", borderwidth=2)
            date_entry.pack()

            lbl(card, "Select Time").pack(pady=(15, 3))
            time_var = tk.StringVar(card)
            time_options = [f"{h:02d}:{m:02d}" for h in range(9, 17) for m in (0, 30)]
            time_dropdown = tk.OptionMenu(card, time_var, *time_options)
            time_dropdown.config(width=25, font=FONT_MAIN, bg="white", relief="solid", bd=1)
            time_dropdown.pack()

            def load_doctors():
                try:
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("SELECT doctor_id, name, specialty FROM doctors")
                    doctors = cursor.fetchall()
                    conn.close()

                    menu = doctor_dropdown["menu"]
                    menu.delete(0, "end")
                    for doc_id, name, spec in doctors:
                        display = f"{doc_id} - Dr. {name} ({spec})"
                        menu.add_command(label=display, command=lambda val=display: doctor_var.set(val))
                except Exception as e:
                    messagebox.showerror("Error", f"Could not load doctors:\n{e}")

            def submit_appointment():
                selected_doctor = doctor_var.get()
                selected_date = date_entry.get()
                selected_time = time_var.get()
                if not selected_doctor or not selected_date or not selected_time:
                    messagebox.showwarning("Missing", "Please fill in all fields.")
                    return
                doctor_id = selected_doctor.split(" - ")[0]
                full_datetime = f"{selected_date} {selected_time}:00"
                try:
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO appointments (patient_id, doctor_id, appointment_date, status)
                        VALUES (%s, %s, %s, 'Scheduled')
                    """, (patient_id, doctor_id, full_datetime))
                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Success", "Appointment booked.")
                    appt_win.destroy()
                    refresh_dashboard()
                except Exception as e:
                    messagebox.showerror("Error", f"Could not book:\n{e}")

            load_doctors()

            tk.Button(card, text="Book Appointment", command=submit_appointment,
                      bg=BTN_PRIMARY, fg="white", font=FONT_MAIN,
                      activebackground="#b71c1c", cursor="hand2", width=22).pack(pady=(25, 10))

        # Main window
        window = tk.Tk()
        window.title("Patient Dashboard")
        window.geometry("670x560")
        window.configure(bg=BG_COLOR)
        window.resizable(False, False)

        tk.Label(window, text=f"Welcome, {patient_name}", font=("Segoe UI", 16, "bold"),
                 bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=15)
        tk.Label(window, text="Your Appointments", font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_COLOR).pack()

        canvas = tk.Canvas(window, bg=BG_COLOR, highlightthickness=0)
        scrollbar = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(15, 0))
        scrollbar.pack(side="right", fill="y")

        load_appointments()

        button_frame = tk.Frame(window, bg=BG_COLOR)
        button_frame.pack(pady=15)

        tk.Button(button_frame, text="Make Appointment", command=make_appointment,
                  width=22, bg=BTN_PRIMARY, fg="white").pack(pady=5)
        tk.Button(button_frame, text="Change Password", command=change_password,
                  width=22, bg=BTN_SUCCESS, fg="white").pack(pady=5)
        tk.Button(window, text="Logout", command=lambda: [window.destroy(), login.run()],
                  bg=BTN_PRIMARY, fg="white", font=FONT_MAIN, width=10).pack(pady=(5, 15))

    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong:\n{e}")

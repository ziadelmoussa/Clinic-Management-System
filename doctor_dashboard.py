import tkinter as tk
from tkinter import messagebox, filedialog
from db_config import connect_db, hash_password
from fpdf import FPDF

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


def run(user_id):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT d.name, d.doctor_id
            FROM doctors d
            JOIN users u ON d.user_id = u.user_id
            WHERE u.user_id = %s
        """, (user_id,))
        data = cursor.fetchone()
        conn.close()

        if not data:
            messagebox.showerror("Error", "Doctor not found.")
            return

        doctor_name, doctor_id = data

        def refresh():
            window.destroy()
            run(user_id)

        def change_password():
            pw_win = tk.Toplevel()
            pw_win.title("Change Password")
            pw_win.geometry("360x370")
            pw_win.configure(bg=BG_COLOR)

            card = tk.Frame(pw_win, bg=CARD_COLOR, bd=1, relief="ridge",
                            highlightbackground=BTN_PRIMARY, highlightthickness=1.5)
            card.place(relx=0.5, rely=0.5, anchor="center", width=300, height=310)

            tk.Label(card, text="Change Password", font=("Segoe UI", 14, "bold"),
                     bg=CARD_COLOR, fg=TEXT_COLOR).pack(pady=(15, 10))

            def lbl(text):
                return tk.Label(card, text=text, bg=CARD_COLOR, font=FONT_MAIN, fg=TEXT_COLOR, anchor="w")

            lbl("Current Password").pack(fill="x", padx=25)
            entry_old = tk.Entry(card, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_old.pack(fill="x", padx=25, pady=(0, 10), ipady=4)

            lbl("New Password").pack(fill="x", padx=25)
            entry_new = tk.Entry(card, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_new.pack(fill="x", padx=25, pady=(0, 10), ipady=4)

            lbl("Confirm New Password").pack(fill="x", padx=25)
            entry_confirm = tk.Entry(card, show="*", font=FONT_MAIN, relief="solid", bd=1)
            entry_confirm.pack(fill="x", padx=25, pady=(0, 10), ipady=4)

            def submit():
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

            tk.Button(card, text="Update Password", command=submit,
                      bg=BTN_SUCCESS, fg="white", font=FONT_MAIN,
                      activebackground="#388e3c", cursor="hand2", relief="flat").pack(
                      fill="x", padx=25, pady=(10, 15), ipady=6)

        def load_appointments():
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT a.appointment_id, a.appointment_date, p.name, a.status
                    FROM appointments a
                    JOIN patients p ON a.patient_id = p.patient_id
                    WHERE a.doctor_id = %s
                    ORDER BY a.appointment_date
                """, (doctor_id,))
                appointments = cursor.fetchall()
                conn.close()

                for widget in scrollable_frame.winfo_children():
                    widget.destroy()

                if appointments:
                    for appt_id, appt_date, patient_name, status in appointments:
                        card = tk.Frame(scrollable_frame, bg=CARD_COLOR, relief="ridge", bd=2,
                                        highlightbackground=BTN_PRIMARY, highlightthickness=1)
                        card.pack(padx=15, pady=8, fill="x")

                        tk.Label(card, text=f"{appt_date} | {patient_name} | {status}",
                                 bg=CARD_COLOR, font=FONT_MAIN, fg=TEXT_COLOR).grid(row=0, column=0, padx=10, pady=5, sticky="w")

                        btn_frame = tk.Frame(card, bg=CARD_COLOR)
                        btn_frame.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="w")

                        tk.Button(btn_frame, text="Add/View Record", command=lambda a=appt_id: add_view_record(a),
                                  bg=BTN_PRIMARY, fg="white", width=15).pack(side="left", padx=4)

                        if status == "Scheduled":
                            tk.Button(btn_frame, text="Mark Completed", command=lambda a=appt_id: update_status(a, "Completed"),
                                      bg=BTN_SUCCESS, fg="white", width=15).pack(side="left", padx=4)
                            tk.Button(btn_frame, text="Cancel", command=lambda a=appt_id: update_status(a, "Cancelled"),
                                      bg=BTN_DANGER, fg="white", width=10).pack(side="left", padx=4)

                        tk.Button(btn_frame, text="Generate PDF", command=lambda a=appt_id: generate_pdf(a),
                                  bg=BTN_NEUTRAL, fg="black", width=14).pack(side="left", padx=4)
                else:
                    tk.Label(scrollable_frame, text="No appointments found.", bg=BG_COLOR,
                             font=FONT_MAIN, fg=TEXT_COLOR).pack(pady=10)
            except Exception as e:
                messagebox.showerror("Error", f"Could not load appointments:\n{e}")

        def update_status(appointment_id, new_status):
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("UPDATE appointments SET status = %s WHERE appointment_id = %s", (new_status, appointment_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"Status updated to {new_status}")
                refresh()
            except Exception as e:
                messagebox.showerror("Error", f"Could not update status:\n{e}")

        def add_view_record(appointment_id):
            win = tk.Toplevel()
            win.title("Medical Record")
            win.geometry("420x450")
            win.configure(bg=BG_COLOR)

            tk.Label(win, text="Medical Record", font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=10)

            labels = ["Diagnosis", "Prescription", "Notes"]
            entries = {}

            for label in labels:
                tk.Label(win, text=label, bg=BG_COLOR, fg=TEXT_COLOR, font=FONT_MAIN, anchor="w").pack(fill="x", padx=20, pady=(5, 0))
                entry = tk.Text(win, height=2, wrap="word", font=("Segoe UI", 10))
                entry.pack(padx=20, fill="x")
                entries[label] = entry

            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT diagnosis, prescription, notes
                    FROM medical_records
                    WHERE appointment_id = %s
                """, (appointment_id,))
                result = cursor.fetchone()
                conn.close()

                if result:
                    for i, key in enumerate(labels):
                        entries[key].insert("1.0", result[i])
            except Exception as e:
                messagebox.showerror("Error", f"Could not load medical record:\n{e}")

            def save():
                diagnosis = entries["Diagnosis"].get("1.0", "end").strip()
                prescription = entries["Prescription"].get("1.0", "end").strip()
                notes = entries["Notes"].get("1.0", "end").strip()

                try:
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM medical_records WHERE appointment_id = %s", (appointment_id,))
                    exists = cursor.fetchone()[0]

                    if exists:
                        cursor.execute("""
                            UPDATE medical_records
                            SET diagnosis = %s, prescription = %s, notes = %s
                            WHERE appointment_id = %s
                        """, (diagnosis, prescription, notes, appointment_id))
                    else:
                        cursor.execute("""
                            INSERT INTO medical_records (appointment_id, diagnosis, prescription, notes)
                            VALUES (%s, %s, %s, %s)
                        """, (appointment_id, diagnosis, prescription, notes))

                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Success", "Medical record saved.")
                    win.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save:\n{e}")

            tk.Button(win, text="Save Record", command=save, bg=BTN_PRIMARY, fg="white", width=20).pack(pady=15)

        def generate_pdf(appointment_id):
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT d.name, p.name, a.appointment_date, m.diagnosis, m.prescription, m.notes
                    FROM appointments a
                    JOIN doctors d ON a.doctor_id = d.doctor_id
                    JOIN patients p ON a.patient_id = p.patient_id
                    JOIN medical_records m ON a.appointment_id = m.appointment_id
                    WHERE a.appointment_id = %s
                """, (appointment_id,))
                data = cursor.fetchone()
                conn.close()

                if not data:
                    messagebox.showwarning("No Record", "No medical record found for this appointment.")
                    return

                doctor, patient, date, diagnosis, prescription, notes = data
                formatted_date = date.strftime("%Y-%m-%d_%H-%M")
                default_filename = f"Medical_Record_{patient}_{formatted_date}.pdf"
                filepath = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=default_filename,
                                                        filetypes=[("PDF files", "*.pdf")])
                if not filepath:
                    return

                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)

                pdf.cell(200, 10, txt="Medical Record", ln=True, align="C")
                pdf.ln(10)
                pdf.cell(200, 10, txt=f"Doctor: Dr. {doctor}", ln=True)
                pdf.cell(200, 10, txt=f"Patient: {patient}", ln=True)
                pdf.cell(200, 10, txt=f"Date: {date}", ln=True)
                pdf.ln(5)
                pdf.multi_cell(0, 10, txt=f"Diagnosis:\n{diagnosis}\n\nPrescription:\n{prescription}\n\nNotes:\n{notes}")
                pdf.output(filepath)
                messagebox.showinfo("PDF Saved", f"PDF saved as:\n{filepath}")
            except Exception as e:
                messagebox.showerror("PDF Error", f"Could not generate PDF:\n{e}")

        # === Main Window ===
        window = tk.Tk()
        window.title("Doctor Dashboard")
        window.geometry("780x560")
        window.configure(bg=BG_COLOR)
        window.resizable(False, False)

        tk.Label(window, text=f"Welcome, Dr. {doctor_name}", font=("Segoe UI", 16, "bold"),
                 bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=15)

        canvas = tk.Canvas(window, bg=BG_COLOR, highlightthickness=0)
        scrollbar = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")

        load_appointments()

        btn_frame = tk.Frame(window, bg=BG_COLOR)
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="Change Password", command=change_password,
                  bg=BTN_SUCCESS, fg="white", width=20).pack(pady=5)

        tk.Button(window, text="Logout", command=lambda: [window.destroy(), __import__('login').run()],
                  bg=BTN_DANGER, fg="white", width=10).pack(pady=10)

    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong:\n{e}")


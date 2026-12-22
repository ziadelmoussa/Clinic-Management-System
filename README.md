# Clinic Management System

A desktop app for running a small clinic, with separate dashboards for admins, doctors, and patients. I built this with a teammate as a second-year database course project.

## Features
- Admins add doctors, delete users, reset passwords and see clinic totals
- Doctors manage appointments, write medical records and export them as PDFs
- Patients sign up, book and cancel appointments
- Passwords are stored as SHA-256 hashes

## Built with
Python, Tkinter, tkcalendar, MySQL, PyMySQL, FPDF

## Run it
1. Start a local MySQL or MariaDB server (XAMPP is an easy option).
2. Import `schema.sql` using phpMyAdmin or MySQL Workbench, or run `mysql -u root -p < schema.sql`.
3. Install packages: `pip install -r requirements.txt`
4. Set your database password in `db_config.py` if you have one.
5. Start the app: `python login.py`

Demo admin login: `admin` / `admin123`

## Screenshots
![Login](screenshots/login.png)
![Admin dashboard](screenshots/admin.png)
![Doctor dashboard](screenshots/doctor.png)
![Patient dashboard](screenshots/patient.png)

## Database design
![ER diagram](screenshots/er-diagram.png)

## Known limitations
- Runs against a local database only
- Password hashes are unsalted, and resets use a fixed default password
- The same doctor time slot can be booked twice

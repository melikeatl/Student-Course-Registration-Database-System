# Student Course Registration System (B-Level)


## Quick start (Mac)

1. Unzip the package and open Terminal in the folder.

2. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create the database (SQLite) and demo users (script will auto-create when first run).

5. Run the app:

```bash
python3 app.py
```

6. Open browser:
- Student login: http://127.0.0.1:5000/student/login
- Admin login: http://127.0.0.1:5000/admin/login
- Register: http://127.0.0.1:5000/register

Demo credentials created automatically on first run:
- Admin: username `admin` password `adminpass`
- Student: username `student1` password `studentpass`

## Files to submit to LMS
- `student-course-registration-full.zip` (this entire project)
- `database.sql` (Oracle DDL) as a separate file

If you want me to remove sample data or change anything (e.g., Oracle-only setup), tell me.

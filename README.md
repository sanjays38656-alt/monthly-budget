# Monthly Budget Planner

A beginner-friendly full-stack personal finance web app.

## Features
- Monthly income and expense dashboard
- Add and delete transactions
- Set or update a monthly spending budget
- Budget usage progress indicator
- Expense breakdown by category
- Filter records by month
- SQLite database (created automatically)
- JSON summary API at `/api/summary?month=YYYY-MM`
- Responsive HTML and CSS interface

## Technology
- Frontend: HTML5, CSS3, Jinja templates
- Backend: Python and Flask
- Database: SQLite

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open Command Prompt inside the extracted `Monthly_Budget_Planner` folder.
4. Run:
   ```bash
   py -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.

## Run on Termux (Android)
```bash
pkg update
pkg install python
cd Monthly_Budget_Planner
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your mobile browser.

The `budget.db` file is generated automatically in the project folder when the app starts. Keep it to preserve your data.

## Main project structure
```text
Monthly_Budget_Planner/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    └── style.css
```

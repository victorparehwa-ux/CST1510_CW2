[README.md](https://github.com/user-attachments/files/36900892/README.md)
# CST1510 CW2 – COVID-19 Data Explorer

A multi-page Streamlit app that loads country-level COVID-19 data from the [disease.sh API](https://disease.sh/v3/covid-19/countries) into SQLite. Users must register and log in (passwords are hashed with bcrypt) before they can search the data, view charts and, if they are admins, add, edit and delete records.

**Author:** Victor Dzingai (M01090690) · **Module:** CST1510 · **Year:** 2026/27

## Features

- **Data pipeline:** `fetch_data.py` downloads and cleans the data into `DATA/raw.csv`; `load_data.py` loads it into the SQLite database.
- **Register and log in:** bcrypt-hashed passwords, minimum 8 characters, roles (`user` or `admin`) stored in the database.
- **Data page:** search any column and sort the table.
- **Dashboard page:** choose a group and a measure, filter values, optionally ignore zero values, and view metrics and charts. A `death_rate` column (deaths / cases) is calculated by the `DataAnalyzer` class.
- **Manage page (admins only):** add, edit and delete records.
- **Tests:** 11 pytest tests using an in-memory SQLite database.

## Requirements

- Python 3.10 or newer
- Internet access for `fetch_data.py` (the repository already includes `DATA/raw.csv`)

## Install

```bash
# 1. create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. install the packages
pip install -r requirements.txt
```

## Set up the data

`DATA/app.db` is not stored in the repository, so build it first:

```bash
python fetch_data.py     # optional: downloads fresh data into DATA/raw.csv
python load_data.py      # creates DATA/app.db and fills the records table
```

## Run the app

Run this from the project root:

```bash
streamlit run main.py
```

Open the address shown in the terminal (usually http://localhost:8501), register an account on the **Register** tab, then log in on the **Log in** tab.

### Admin access

New accounts have the role `user`, so the **Manage** page shows "Only admins can manage the data." To make an account an admin, run this from the project root (replace `YOUR_USERNAME`), then log out and log in again:

```bash
python -c "from app_model.db import connect_database; from app_model.users import update_role; c=connect_database(); update_role(c,'YOUR_USERNAME','admin'); c.close()"
```

## Run the tests

```bash
pytest -v
```

The tests use `sqlite3.connect(":memory:")`, so they never change `DATA/app.db`.

## Project structure

```text
CST1510_CW2/
├── main.py                 # Home page: log in, register, log out
├── pages/
│   ├── 1_Data.py           # Search and sort the records
│   ├── 2_Dashboard.py      # Filters, metrics and charts
│   └── 3_Manage.py         # Add, edit, delete (admins only)
├── app_model/
│   ├── analysis.py         # DataAnalyzer class (death_rate, averages)
│   ├── db.py               # SQLite connection
│   ├── records.py          # CRUD for the records table
│   ├── schema.py           # Creates the users table
│   ├── session.py          # Login state and require_login()
│   └── users.py            # bcrypt hashing, register, login, user CRUD
├── DATA/
│   └── raw.csv             # Cleaned API data (app.db is created locally)
├── .streamlit/
│   └── config.toml         # Theme
├── fetch_data.py           # Download and clean the API data
├── load_data.py            # Load the CSV into SQLite
├── test_app.py             # pytest tests
└── requirements.txt
```

## Security notes

- Passwords are stored only as salted bcrypt hashes.
- SQL values use `?` placeholders. Column names cannot, so they are checked against the real column list before use.
- Every page calls `require_login()`, and the Manage page also checks for the `admin` role.
- `DATA/app.db`, `DATA/users.txt`, `.streamlit/secrets.toml`, `.env` and `.venv` are listed in `.gitignore`.

## Data source

[disease.sh](https://disease.sh/) – Open Disease Data API, `/v3/covid-19/countries`. Zero values in `recovered` and `tests` often mean "not reported", so the dashboard can ignore them.

## Generative AI use

Claude was used to explain concepts, check my code for errors and typos, and suggest tests and the project layout. I wrote and fixed the code myself and can explain it.

# Lab 5 - Library database and website (Flask + MySQL)

## Requirements
Python 3.9+, MySQL Server (8.0.31+ for INTERSECT and EXCEPT), and the MySQL client in the PATH.

## 1. Build the database (from this folder)
    mysql -u root -p < problem2_DDL.sql
    mysql -u root -p < problem2_DML.sql
Run the queries of the pages by hand (optional):
    mysql -u root -p < problem2_Queries.sql

## 2. Run the website
    cd website
    python -m venv venv
    venv\Scripts\activate          (Linux/Mac: source venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env         (Linux/Mac: cp .env.example .env)
Edit `.env` and write your MySQL root password in `DB_PASSWORD`, then:
    python db.py                   (checks the connection)
    python app.py
Open http://127.0.0.1:5000

## Pages
| Page | URL | SQL feature |
|---|---|---|
| F2.1 Above the average | /above-average | Scalar subquery, book_details view (bonus) |
| F2.2 Never borrowed | /never-borrowed | NOT EXISTS |
| F2.3 Best of the category | /best-category | Correlated subquery, book_details view (bonus) |
| F2.4 Active members | /active-members | Derived table (FROM), EXISTS |
| F2.5 Reviews | /reviews | LEFT JOIN, CASE, COALESCE, HAVING |
| F2.6 Countries and people | /countries-people | UNION, UNION ALL, INTERSECT, EXCEPT |
| Search books | /search | WHERE, LIKE, BETWEEN, HAVING (exact rating) |
| Members | /members, /members/add | View & add members (@gmail.com check) |
| Add review | /reviews/add | INSERT review (1-5 rating) |
Lab 3/4 pages (/books, /authors, add / edit / remove) still work.

## Files
`problem2_DDL.sql` (7 tables, ON DELETE CASCADE, CHECK, UNIQUE, book_details view), `problem2_DML.sql` (seed data),
`problem2_Queries.sql` (SQL of F2.1-F2.6, same SQL as the website).
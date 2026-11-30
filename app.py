import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import db

app = Flask(__name__)
app.secret_key = "library-secret-key"

UPLOAD_DIR = os.path.join(app.root_path, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}


def save_file(f):
    if not f or not f.filename:
        return None
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED:
        return None
    name = f"{uuid.uuid4().hex}_{secure_filename(f.filename)}"
    f.save(os.path.join(UPLOAD_DIR, name))
    return name


def remove_file(name):
    if name:
        path = os.path.join(UPLOAD_DIR, name)
        if os.path.exists(path):
            os.remove(path)


@app.route("/")
def index():
    stats = {
        "books": db.query("SELECT COUNT(*) AS c FROM Book")[0]["c"],
        "authors": db.query("SELECT COUNT(*) AS c FROM Author")[0]["c"],
        "members": db.query("SELECT COUNT(*) AS c FROM Member")[0]["c"],
        "reviews": db.query("SELECT COUNT(*) AS c FROM Review")[0]["c"],
    }
    return render_template("index.html", stats=stats)


@app.route("/books")
def books():
    rows = db.query("SELECT * FROM book_details ORDER BY book_id")
    return render_template("books.html", books=rows)


@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    authors = db.query("SELECT * FROM Author ORDER BY name")
    publishers = db.query("SELECT * FROM Publisher ORDER BY name")
    categories = db.query("SELECT * FROM Category ORDER BY name")

    if request.method == "POST":
        title = request.form["title"].strip()
        price = float(request.form["price"])
        year = request.form.get("publish_year") or None
        author_id = int(request.form["author_id"])
        publisher_id = int(request.form["publisher_id"])
        category_id = int(request.form["category_id"])
        cover = save_file(request.files.get("cover"))

        db.execute(
            """INSERT INTO Book (title, price, publish_year, author_id, publisher_id, category_id, cover)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (title, price, year, author_id, publisher_id, category_id, cover)
        )
        flash("Book added")
        return redirect(url_for("books"))

    return render_template(
        "book_form.html",
        book=None,
        authors=authors,
        publishers=publishers,
        categories=categories
    )

@app.route("/members")
def members():
    rows = db.query("SELECT member_id, name, email, join_date FROM Member ORDER BY member_id")
    sections = [{"heading": "Library Members", "rows": rows}]
    return render_template("report.html", title="Members", sections=sections)

@app.route("/members/add", methods=["GET", "POST"])
def add_member():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        join_date = request.form["join_date"]

        if not email.endswith("@gmail.com") or len(email) <= 10:
            flash("Email must end with @gmail.com")
            return render_template("member_form.html")

        try:
            db.execute(
                "INSERT INTO Member (name, email, join_date) VALUES (%s, %s, %s)",
                (name, email, join_date)
            )
            flash("Member added")
            return redirect(url_for("members"))
        except Exception:
            flash("This email is already registered")
    return render_template("member_form.html")

@app.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    book = db.query("SELECT * FROM Book WHERE book_id = %s", (book_id,))[0]
    authors = db.query("SELECT * FROM Author ORDER BY name")
    publishers = db.query("SELECT * FROM Publisher ORDER BY name")
    categories = db.query("SELECT * FROM Category ORDER BY name")

    if request.method == "POST":
        title = request.form["title"].strip()
        price = float(request.form["price"])
        year = request.form.get("publish_year") or None
        author_id = int(request.form["author_id"])
        publisher_id = int(request.form["publisher_id"])
        category_id = int(request.form["category_id"])

        cover = book["cover"]
        new_cover = save_file(request.files.get("cover"))
        if new_cover:
            remove_file(cover)
            cover = new_cover

        db.execute(
            """UPDATE Book
               SET title=%s, price=%s, publish_year=%s, author_id=%s, publisher_id=%s, category_id=%s, cover=%s
               WHERE book_id=%s""",
            (title, price, year, author_id, publisher_id, category_id, cover, book_id)
        )
        flash("Book updated")
        return redirect(url_for("books"))

    return render_template(
        "book_form.html",
        book=book,
        authors=authors,
        publishers=publishers,
        categories=categories
    )


@app.route("/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    rows = db.query("SELECT cover FROM Book WHERE book_id = %s", (book_id,))
    if rows:
        remove_file(rows[0]["cover"])
        db.execute("DELETE FROM Book WHERE book_id = %s", (book_id,))
        flash("Book deleted")
    return redirect(url_for("books"))


@app.route("/authors")
def authors():
    rows = db.query("SELECT * FROM Author ORDER BY author_id")
    return render_template("authors.html", authors=rows)


@app.route("/authors/add", methods=["GET", "POST"])
def add_author():
    if request.method == "POST":
        name = request.form["name"].strip()
        country = request.form.get("country", "").strip() or None
        image = save_file(request.files.get("image"))
        db.execute(
            "INSERT INTO Author (name, country, image) VALUES (%s, %s, %s)",
            (name, country, image)
        )
        flash("Author added")
        return redirect(url_for("authors"))
    return render_template("author_form.html", author=None)


@app.route("/authors/edit/<int:author_id>", methods=["GET", "POST"])
def edit_author(author_id):
    author = db.query("SELECT * FROM Author WHERE author_id = %s", (author_id,))[0]
    if request.method == "POST":
        name = request.form["name"].strip()
        country = request.form.get("country", "").strip() or None
        image = author["image"]
        new_img = save_file(request.files.get("image"))
        if new_img:
            remove_file(image)
            image = new_img
        db.execute(
            "UPDATE Author SET name=%s, country=%s, image=%s WHERE author_id=%s",
            (name, country, image, author_id)
        )
        flash("Author updated")
        return redirect(url_for("authors"))
    return render_template("author_form.html", author=author)


@app.route("/authors/delete/<int:author_id>", methods=["POST"])
def delete_author(author_id):
    rows = db.query("SELECT image FROM Author WHERE author_id = %s", (author_id,))
    if rows:
        remove_file(rows[0]["image"])
        db.execute("DELETE FROM Author WHERE author_id = %s", (author_id,))
        flash("Author deleted")
    return redirect(url_for("authors"))

@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    min_p = request.args.get("min_price", "").strip()
    max_p = request.args.get("max_price", "").strip()
    cat_id = request.args.get("category_id", "").strip()
    rating = request.args.get("rating", "").strip()

    sql = """
        SELECT b.book_id, b.title, b.price, ROUND(COALESCE(AVG(r.rating), 0), 2) AS avg_rating
        FROM Book b
        LEFT JOIN Review r ON b.book_id = r.book_id
        WHERE 1=1
    """
    params = []

    if q:
        sql += " AND b.title LIKE %s"
        params.append(f"%{q}%")
    if min_p:
        sql += " AND b.price >= %s"
        params.append(float(min_p))
    if max_p:
        sql += " AND b.price <= %s"
        params.append(float(max_p))
    if cat_id:
        sql += " AND b.category_id = %s"
        params.append(int(cat_id))

    sql += " GROUP BY b.book_id, b.title, b.price"

    if rating:
        sql += " HAVING ROUND(COALESCE(AVG(r.rating), 0), 2) = ROUND(%s, 2)"
        params.append(float(rating))

    sql += " ORDER BY b.price ASC"
    results = db.query(sql, params)
    categories = db.query("SELECT * FROM Category ORDER BY name")
    return render_template(
        "search.html",
        results=results,
        categories=categories,
        q=q,
        min_price=min_p,
        max_price=max_p,
        category_id=cat_id,
        rating=rating
    )


@app.route("/above-average")
def above_average():
    rows = db.query("""
        SELECT title, price, ROUND((SELECT AVG(price) FROM Book), 2) AS library_avg_price
        FROM book_details
        WHERE price > (SELECT AVG(price) FROM Book)
        ORDER BY price DESC
    """)
    sections = [{"heading": "Books above library average price", "rows": rows}]
    return render_template("report.html", title="Above the Average", sections=sections)


@app.route("/never-borrowed")
def never_borrowed():
    books_rows = db.query("""
        SELECT b.book_id, b.title
        FROM Book b
        WHERE NOT EXISTS (
            SELECT * FROM Loan l WHERE l.book_id = b.book_id
        )
    """)
    members_rows = db.query("""
        SELECT m.member_id, m.name
        FROM Member m
        WHERE NOT EXISTS (
            SELECT * FROM Loan l WHERE l.member_id = m.member_id
        )
    """)
    sections = [
        {"heading": "Books never borrowed", "rows": books_rows},
        {"heading": "Members who never borrowed a book", "rows": members_rows}
    ]
    return render_template("report.html", title="Never Borrowed", sections=sections)


@app.route("/best-category")
def best_category():
    top_books = db.query("""
        SELECT category, title, price
        FROM book_details b1
        WHERE price = (
            SELECT MAX(b2.price)
            FROM book_details b2
            WHERE b2.category_id = b1.category_id
        )
    """)
    above_cat = db.query("""
        SELECT category, title, price
        FROM book_details b1
        WHERE price > (
            SELECT AVG(b2.price)
            FROM book_details b2
            WHERE b2.category_id = b1.category_id
        )
    """)
    sections = [
        {"heading": "Most expensive book per category", "rows": top_books},
        {"heading": "Books above category average price", "rows": above_cat}
    ]
    return render_template("report.html", title="Best of the Category", sections=sections)


@app.route("/active-members")
def active_members():
    members_rows = db.query("""
        SELECT
            t.member_id,
            t.name,
            t.loan_count,
            ROUND((
                SELECT AVG(cnt)
                FROM (
                    SELECT COUNT(l2.loan_id) AS cnt
                    FROM Member m2
                    LEFT JOIN Loan l2 ON m2.member_id = l2.member_id
                    GROUP BY m2.member_id
                ) x
            ), 2) AS avg_loans_per_member
        FROM (
            SELECT m.member_id, m.name, COUNT(l.loan_id) AS loan_count
            FROM Member m
            LEFT JOIN Loan l ON m.member_id = l.member_id
            GROUP BY m.member_id, m.name
        ) t
        WHERE t.loan_count > (
            SELECT AVG(cnt)
            FROM (
                SELECT COUNT(l3.loan_id) AS cnt
                FROM Member m3
                LEFT JOIN Loan l3 ON m3.member_id = l3.member_id
                GROUP BY m3.member_id
            ) y
        )
    """)
    authors_rows = db.query("""
        SELECT a.author_id, a.name
        FROM Author a
        WHERE EXISTS (
            SELECT *
            FROM Book b
            JOIN Loan l ON b.book_id = l.book_id
            WHERE b.author_id = a.author_id
        )
    """)
    sections = [
        {"heading": "Members with more loans than average", "rows": members_rows},
        {"heading": "Authors with at least one borrowed book", "rows": authors_rows}
    ]
    return render_template("report.html", title="Active Members", sections=sections)


@app.route("/reviews")
def reviews():
    summary_rows = db.query("""
        SELECT
            b.title,
            COUNT(r.review_id) AS reviews_count,
            ROUND(COALESCE(AVG(r.rating), 0), 2) AS avg_rating,
            CASE
                WHEN COUNT(r.review_id) = 0 THEN 'No review'
                WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
                WHEN AVG(r.rating) >= 3.5 THEN 'Good'
                ELSE 'Fair'
            END AS status
        FROM Book b
        LEFT JOIN Review r ON b.book_id = r.book_id
        GROUP BY b.book_id, b.title
    """)
    top_rows = db.query("""
        SELECT
            b.title,
            ROUND(AVG(r.rating), 2) AS avg_rating
        FROM Book b
        JOIN Review r ON b.book_id = r.book_id
        GROUP BY b.book_id, b.title
        HAVING AVG(r.rating) > (SELECT AVG(rating) FROM Review)
    """)
    sections = [
        {"heading": "Books ratings summary", "rows": summary_rows},
        {"heading": "Books rated higher than overall average", "rows": top_rows}
    ]
    return render_template("report.html", title="Reviews", sections=sections)


@app.route("/countries-people")
def countries_people():
    c_union = db.query("""
        SELECT country FROM Author WHERE country IS NOT NULL
        UNION
        SELECT country FROM Publisher WHERE country IS NOT NULL
        ORDER BY country
    """)
    c_inter = db.query("""
        SELECT country FROM Author WHERE country IS NOT NULL
        INTERSECT
        SELECT country FROM Publisher WHERE country IS NOT NULL
    """)
    c_except = db.query("""
        SELECT country FROM Author WHERE country IS NOT NULL
        EXCEPT
        SELECT country FROM Publisher WHERE country IS NOT NULL
    """)
    people = db.query("""
        SELECT name, 'Author' AS type FROM Author
        UNION ALL
        SELECT name, 'Member' AS type FROM Member
        ORDER BY name
    """)
    sections = [
        {"heading": "All countries (Authors and Publishers)", "rows": c_union},
        {"heading": "Countries with both Author and Publisher", "rows": c_inter},
        {"heading": "Countries with Author but no Publisher", "rows": c_except},
        {"heading": "Authors and Members list", "rows": people}
    ]
    return render_template("report.html", title="Countries and People", sections=sections)


if __name__ == "__main__":
    app.run(debug=True)
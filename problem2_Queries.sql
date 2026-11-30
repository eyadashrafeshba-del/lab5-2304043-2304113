USE libraryDB;

-- F2.1
SELECT title, price, ROUND((SELECT AVG(price) FROM Book), 2) AS library_avg_price
FROM book_details
WHERE price > (SELECT AVG(price) FROM Book)
ORDER BY price DESC;

-- F2.2
SELECT b.book_id, b.title
FROM Book b
WHERE NOT EXISTS (
    SELECT * FROM Loan l WHERE l.book_id = b.book_id
);

SELECT m.member_id, m.name
FROM Member m
WHERE NOT EXISTS (
    SELECT * FROM Loan l WHERE l.member_id = m.member_id
);

-- F2.3
SELECT category, title, price
FROM book_details b1
WHERE price = (
    SELECT MAX(b2.price)
    FROM book_details b2
    WHERE b2.category_id = b1.category_id
);

SELECT category, title, price
FROM book_details b1
WHERE price > (
    SELECT AVG(b2.price)
    FROM book_details b2
    WHERE b2.category_id = b1.category_id
);

-- F2.4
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
);

SELECT a.author_id, a.name
FROM Author a
WHERE EXISTS (
    SELECT *
    FROM Book b
    JOIN Loan l ON b.book_id = l.book_id
    WHERE b.author_id = a.author_id
);

-- F2.5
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
GROUP BY b.book_id, b.title;

SELECT
    b.title,
    ROUND(AVG(r.rating), 2) AS avg_rating
FROM Book b
JOIN Review r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM Review);

-- F2.6
SELECT country FROM Author WHERE country IS NOT NULL
UNION
SELECT country FROM Publisher WHERE country IS NOT NULL
ORDER BY country;

SELECT country FROM Author WHERE country IS NOT NULL
INTERSECT
SELECT country FROM Publisher WHERE country IS NOT NULL;

SELECT country FROM Author WHERE country IS NOT NULL
EXCEPT
SELECT country FROM Publisher WHERE country IS NOT NULL;

SELECT name, 'Author' AS type FROM Author
UNION ALL
SELECT name, 'Member' AS type FROM Member
ORDER BY name;

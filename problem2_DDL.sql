DROP DATABASE IF EXISTS libraryDB;
CREATE DATABASE libraryDB;
USE libraryDB;

CREATE TABLE Author (
    author_id INT AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60),
    image VARCHAR(255),
    CONSTRAINT PK_Author PRIMARY KEY (author_id)
);

CREATE TABLE Publisher (
    publisher_id INT AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60),
    CONSTRAINT PK_Publisher PRIMARY KEY (publisher_id)
);

CREATE TABLE Category (
    category_id INT AUTO_INCREMENT,
    name VARCHAR(60) NOT NULL,
    CONSTRAINT PK_Category PRIMARY KEY (category_id),
    CONSTRAINT UQ_Category_Name UNIQUE (name)
);

CREATE TABLE Book (
    book_id INT AUTO_INCREMENT,
    title VARCHAR(150) NOT NULL,
    price DECIMAL(8, 2) NOT NULL,
    publish_year INT,
    author_id INT NOT NULL,
    publisher_id INT NOT NULL,
    category_id INT NOT NULL,
    cover VARCHAR(255),
    CONSTRAINT PK_Book PRIMARY KEY (book_id),
    CONSTRAINT CHK_Book_Price CHECK (price >= 0),
    CONSTRAINT FK_Book_Author FOREIGN KEY (author_id) REFERENCES Author(author_id) ON DELETE CASCADE,
    CONSTRAINT FK_Book_Publisher FOREIGN KEY (publisher_id) REFERENCES Publisher(publisher_id) ON DELETE CASCADE,
    CONSTRAINT FK_Book_Category FOREIGN KEY (category_id) REFERENCES Category(category_id) ON DELETE CASCADE
);

CREATE TABLE Member (
    member_id INT AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL,
    join_date DATE NOT NULL,
    CONSTRAINT PK_Member PRIMARY KEY (member_id),
    CONSTRAINT UQ_Member_Email UNIQUE (email),
    CONSTRAINT CHK_Member_Email CHECK (email LIKE '%_@gmail.com')
);

CREATE TABLE Loan (
    loan_id INT AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    return_date DATE,
    CONSTRAINT PK_Loan PRIMARY KEY (loan_id),
    CONSTRAINT FK_Loan_Book FOREIGN KEY (book_id) REFERENCES Book(book_id) ON DELETE CASCADE,
    CONSTRAINT FK_Loan_Member FOREIGN KEY (member_id) REFERENCES Member(member_id) ON DELETE CASCADE
);

CREATE TABLE Review (
    review_id INT AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    rating INT NOT NULL,
    review_date DATE NOT NULL,
    CONSTRAINT PK_Review PRIMARY KEY (review_id),
    CONSTRAINT CHK_Review_Rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT UQ_Review_Book_Member UNIQUE (book_id, member_id),
    CONSTRAINT FK_Review_Book FOREIGN KEY (book_id) REFERENCES Book(book_id) ON DELETE CASCADE,
    CONSTRAINT FK_Review_Member FOREIGN KEY (member_id) REFERENCES Member(member_id) ON DELETE CASCADE
);

CREATE VIEW book_details AS
SELECT
    b.book_id,
    b.title,
    b.price,
    b.publish_year,
    b.cover,
    b.author_id,
    a.name AS author,
    a.country AS author_country,
    b.publisher_id,
    p.name AS publisher,
    p.country AS publisher_country,
    b.category_id,
    c.name AS category
FROM Book b
JOIN Author a ON b.author_id = a.author_id
JOIN Publisher p ON b.publisher_id = p.publisher_id
JOIN Category c ON b.category_id = c.category_id;
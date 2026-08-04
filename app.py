import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from data_models import db, Author, Book

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data', 'library.sqlite')
app.config['SECRET_KEY'] = 'book-alchemy-secret-key'

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def home():
    sort_by = request.args.get('sort_by', '')
    search = request.args.get('search', '')
    query = Book.query.join(Author)
    if search:
        query = query.filter(Book.title.ilike(f'%{search}%'))
    if sort_by == 'title':
        query = query.order_by(Book.title)
    elif sort_by == 'author':
        query = query.order_by(Author.name)
    books = query.all()
    return render_template('home.html', books=books, search_query=search, sort_by=sort_by)


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    if request.method == 'POST':
        name = request.form.get('name')
        birth_date = request.form.get('birthdate')
        date_of_death = request.form.get('date_of_death')
        author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(author)
        db.session.commit()
        flash(f"Author '{name}' added successfully!")
        return redirect(url_for('add_author'))
    return render_template('add_author.html')


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    authors = Author.query.order_by(Author.name).all()
    if request.method == 'POST':
        isbn = request.form.get('isbn')
        title = request.form.get('title')
        pub_year = request.form.get('publication_year')
        author_id = request.form.get('author_id')
        book = Book(isbn=isbn, title=title, publication_year=int(pub_year) if pub_year else None, author_id=int(author_id))
        db.session.add(book)
        db.session.commit()
        flash(f"Book '{title}' added successfully!")
        return redirect(url_for('add_book'))
    return render_template('add_book.html', authors=authors)


@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    if book:
        author = book.author
        db.session.delete(book)
        db.session.commit()
        if author and not author.books:
            db.session.delete(author)
            db.session.commit()
        flash(f"Book '{book.title}' deleted!")
    return redirect(url_for('home'))


@app.route('/author/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    author = db.session.get(Author, author_id)
    if author:
        db.session.delete(author)
        db.session.commit()
        flash(f"Author '{author.name}' and all their books deleted!")
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)

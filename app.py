from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3


app = Flask(__name__)

app.secret_key = "library_secret"

DB_NAME = "library.db"



# ================= DATABASE =================


def db():

    con = sqlite3.connect(DB_NAME)

    con.row_factory = sqlite3.Row

    return con




def init_db():

    con = db()

    cur = con.cursor()



    # USERS

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        password TEXT

    )
    """)



    # BOOKS

    cur.execute("""
    CREATE TABLE IF NOT EXISTS books(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        bookid TEXT,

        bookname TEXT,

        author TEXT,

        category TEXT,

        copies INTEGER

    )
    """)



    # ISSUE TABLE

    cur.execute("""
    CREATE TABLE IF NOT EXISTS issue(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        student TEXT,

        bookid TEXT,

        bookname TEXT,

        issue_date TEXT,

        return_date TEXT,

        status TEXT

    )
    """)




    # DEFAULT USER

    cur.execute("""
    INSERT OR IGNORE INTO users
    (id,username,password)

    VALUES
    (1,'rani','9976')

    """)



    con.commit()

    con.close()






# ================= LOGIN =================



@app.route("/")

def login():

    return render_template("login.html")





@app.route("/login",methods=["POST"])

def login_check():


    username=request.form["username"]

    password=request.form["password"]



    con=db()


    user=con.execute(

        "SELECT * FROM users WHERE username=? AND password=?",

        (username,password)

    ).fetchone()



    con.close()



    if user:

        session["user"]=username

        return redirect("/dashboard")



    return "Invalid Login"








# ================= DASHBOARD =================



@app.route("/dashboard")

def dashboard():


    if "user" not in session:

        return redirect("/")



    con=db()



    books=con.execute(

        "SELECT COUNT(*) FROM books"

    ).fetchone()[0]



    issued=con.execute(

        "SELECT COUNT(*) FROM issue"

    ).fetchone()[0]



    con.close()



    return render_template(

        "dashboard.html",

        books=books,

        issued=issued

    )







# ================= ADD BOOK =================



@app.route("/add_book",methods=["GET","POST"])

def add_book():



    if request.method=="POST":


        data=request.form


        con=db()



        con.execute("""

        INSERT INTO books

        (bookid,bookname,author,category,copies)

        VALUES(?,?,?,?,?)

        """,

        (

        data["bookid"],

        data["bookname"],

        data["author"],

        data["category"],

        data["copies"]

        ))



        con.commit()

        con.close()



        return redirect("/books")




    return render_template("add_book.html")






# ================= BOOK LIST =================



@app.route("/books")

def books():

    con=db()


    books=con.execute(

        "SELECT * FROM books"

    ).fetchall()



    con.close()



    return render_template(

        "books.html",

        books=books

    )






# ================= EDIT BOOK =================



@app.route("/edit_book/<int:id>",methods=["GET","POST"])

def edit_book(id):


    con=db()



    if request.method=="POST":


        data=request.form



        con.execute("""

        UPDATE books SET

        bookid=?,

        bookname=?,

        author=?,

        category=?,

        copies=?



        WHERE id=?

        """,

        (

        data["bookid"],

        data["bookname"],

        data["author"],

        data["category"],

        data["copies"],

        id

        ))



        con.commit()

        con.close()



        return redirect("/books")




    book=con.execute(

        "SELECT * FROM books WHERE id=?",

        (id,)

    ).fetchone()



    con.close()



    return render_template(

        "edit_book.html",

        book=book

    )
    # ================= DELETE BOOK =================


@app.route("/delete_book/<int:id>")
def delete_book(id):

    con=db()

    con.execute(
        "DELETE FROM books WHERE id=?",
        (id,)
    )

    con.commit()
    con.close()

    return redirect("/books")





# ================= ISSUE BOOK =================


@app.route("/issue_book",methods=["GET","POST"])
def issue_book():


    if request.method=="POST":


        data=request.form


        con=db()



        con.execute("""

        INSERT INTO issue

        (student,bookid,bookname,issue_date,return_date,status)

        VALUES(?,?,?,?,?,?)

        """,

        (

        data["student"],

        data["bookid"],

        data["bookname"],

        data["issue_date"],

        data["return_date"],

        "Issued"

        ))



        con.commit()

        con.close()



        return redirect("/issued_books")




    return render_template("issue_book.html")







# ================= AUTO BOOK SEARCH =================



@app.route("/get_book/<bookid>")
def get_book(bookid):


    con=db()


    book=con.execute(

        "SELECT bookname FROM books WHERE bookid=?",

        (bookid,)

    ).fetchone()



    con.close()



    if book:

        return jsonify({

            "bookname":book["bookname"]

        })



    return jsonify({

        "bookname":""

    })








# ================= ISSUED BOOK LIST =================



@app.route("/issued_books")

def issued_books():


    con=db()



    issued=con.execute(

        "SELECT * FROM issue"

    ).fetchall()



    con.close()



    return render_template(

        "issued_books.html",

        issued=issued

    )








# ================= EDIT ISSUE =================



@app.route("/edit_issue/<int:id>",methods=["GET","POST"])

def edit_issue(id):


    con=db()



    if request.method=="POST":


        data=request.form



        con.execute("""

        UPDATE issue SET

        student=?,

        bookid=?,

        bookname=?,

        issue_date=?,

        return_date=?,

        status=?



        WHERE id=?

        """,

        (

        data["student"],

        data["bookid"],

        data["bookname"],

        data["issue_date"],

        data["return_date"],

        data["status"],

        id

        ))



        con.commit()

        con.close()



        return redirect("/issued_books")






    issue=con.execute(

        "SELECT * FROM issue WHERE id=?",

        (id,)

    ).fetchone()



    con.close()



    return render_template(

        "edit_issue.html",

        issue=issue

    )








# ================= DELETE ISSUE =================



@app.route("/delete_issue/<int:id>")

def delete_issue(id):


    con=db()



    con.execute(

        "DELETE FROM issue WHERE id=?",

        (id,)

    )



    con.commit()

    con.close()



    return redirect("/issued_books")








# ================= RETURN BOOK =================



@app.route("/return_book/<int:id>")

def return_book(id):


    con=db()



    con.execute("""

    UPDATE issue

    SET status='Returned'

    WHERE id=?

    """,

    (id,))



    con.commit()

    con.close()



    return redirect("/issued_books")








# ================= LOGOUT =================



@app.route("/logout")

def logout():


    session.clear()


    return redirect("/")








# ================= RUN =================



if __name__=="__main__":


    init_db()


    app.run(debug=True)
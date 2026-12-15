import os
import re
from flask import Flask, render_template, request
import pymysql

app = Flask(__name__)

DEVELOPER_NAME = os.environ.get("DEVELOPER_NAME", "Udo")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "Password123!")
DB_NAME = os.environ.get("DB_NAME", "phonebook")


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def init_db():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS phonebook (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    person VARCHAR(150) NOT NULL,
                    number VARCHAR(30) NOT NULL
                )
                """
            )
    finally:
        conn.close()


def validate_name(raw_name):
    cleaned = " ".join((raw_name or "").strip().split())
    if not cleaned:
        return None, "Invalid input: Name can not be empty"
    if re.fullmatch(r"[0-9]+", cleaned) or not re.search(r"[A-Za-z]", cleaned):
        return None, "Invalid input: Name of person should be text"
    formatted_name = " ".join(word.capitalize() for word in cleaned.split())
    return formatted_name, None


def validate_number(raw_number):
    cleaned = (raw_number or "").strip()
    if not cleaned:
        return None, "Invalid input: Phone number can not be empty"
    if not re.fullmatch(r"[0-9]+", cleaned):
        return None, "Invalid input: Phone number should be in numeric format"
    return cleaned, None


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        raw_name = request.form.get("username", "")
        formatted_name, err = validate_name(raw_name)
        if err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=err,
                show_result=False,
            )

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT person, number FROM phonebook WHERE LOWER(person) = LOWER(%s)",
                    (formatted_name,),
                )
                rows = cursor.fetchall()
        finally:
            conn.close()

        if rows:
            matches = ", ".join(f"{r['person']} ({r['number']})" for r in rows)
            result_text = f"Found: {matches}"
        else:
            result_text = f"No record found for '{formatted_name}'."

        return render_template(
            "index.html",
            developer_name=DEVELOPER_NAME,
            not_valid=False,
            show_result=True,
            result_html=result_text,
        )

    return render_template(
        "index.html",
        developer_name=DEVELOPER_NAME,
        not_valid=False,
        show_result=False,
    )


@app.route("/add", methods=["GET", "POST"])
def add_contact():
    if request.method == "POST":
        formatted_name, name_err = validate_name(request.form.get("username", ""))
        if name_err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=name_err,
                show_result=False,
            )

        formatted_number, num_err = validate_number(request.form.get("phonenumber", ""))
        if num_err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=num_err,
                show_result=False,
            )

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM phonebook WHERE LOWER(person) = LOWER(%s)",
                    (formatted_name,),
                )
                existing = cursor.fetchone()
                if existing:
                    cursor.execute(
                        "UPDATE phonebook SET person = %s, number = %s WHERE id = %s",
                        (formatted_name, formatted_number, existing["id"]),
                    )
                    msg = f"Updated '{formatted_name}' with number {formatted_number}."
                else:
                    cursor.execute(
                        "INSERT INTO phonebook (person, number) VALUES (%s, %s)",
                        (formatted_name, formatted_number),
                    )
                    msg = f"Added '{formatted_name}' with number {formatted_number}."
        finally:
            conn.close()

        return render_template(
            "add-update.html",
            developer_name=DEVELOPER_NAME,
            action_name="add",
            not_valid=False,
            show_result=True,
            result_html=msg,
        )

    return render_template(
        "add-update.html",
        developer_name=DEVELOPER_NAME,
        action_name="add",
        not_valid=False,
        show_result=False,
    )


@app.route("/update", methods=["GET", "POST"])
def update_contact():
    if request.method == "POST":
        formatted_name, name_err = validate_name(request.form.get("username", ""))
        if name_err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=name_err,
                show_result=False,
            )

        formatted_number, num_err = validate_number(request.form.get("phonenumber", ""))
        if num_err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=num_err,
                show_result=False,
            )

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM phonebook WHERE LOWER(person) = LOWER(%s)",
                    (formatted_name,),
                )
                existing = cursor.fetchone()
                if existing:
                    cursor.execute(
                        "UPDATE phonebook SET person = %s, number = %s WHERE id = %s",
                        (formatted_name, formatted_number, existing["id"]),
                    )
                    msg = f"Updated '{formatted_name}' to {formatted_number}."
                else:
                    cursor.execute(
                        "INSERT INTO phonebook (person, number) VALUES (%s, %s)",
                        (formatted_name, formatted_number),
                    )
                    msg = f"'{formatted_name}' was not found, so added with number {formatted_number}."
        finally:
            conn.close()

        return render_template(
            "add-update.html",
            developer_name=DEVELOPER_NAME,
            action_name="update",
            not_valid=False,
            show_result=True,
            result_html=msg,
        )

    return render_template(
        "add-update.html",
        developer_name=DEVELOPER_NAME,
        action_name="update",
        not_valid=False,
        show_result=False,
    )


@app.route("/delete", methods=["GET", "POST"])
def delete_contact():
    if request.method == "POST":
        formatted_name, name_err = validate_name(request.form.get("username", ""))
        if name_err:
            return render_template(
                "index.html",
                developer_name=DEVELOPER_NAME,
                not_valid=True,
                message=name_err,
                show_result=False,
            )

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM phonebook WHERE LOWER(person) = LOWER(%s)",
                    (formatted_name,),
                )
                deleted_count = cursor.rowcount
        finally:
            conn.close()

        if deleted_count > 0:
            msg = f"Deleted contact '{formatted_name}'."
        else:
            msg = f"No contact named '{formatted_name}' found to delete."

        return render_template(
            "delete.html",
            developer_name=DEVELOPER_NAME,
            not_valid=False,
            show_result=True,
            result_html=msg,
        )

    return render_template(
        "delete.html",
        developer_name=DEVELOPER_NAME,
        not_valid=False,
        show_result=False,
    )


if __name__ == "__main__":
    try:
        init_db()
    except Exception as exc:
        print(f"DB init warning (will retry on request): {exc}")
    app.run(host="0.0.0.0", port=80)

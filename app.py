"""Интернет-магазин игр — курсовая работа ."""

import os
from decimal import Decimal

from flask import (Flask, abort, flash, redirect, render_template,
                   request, session, url_for)
from flask_wtf.csrf import CSRFProtect 
from werkzeug.security import check_password_hash, generate_password_hash

from db import execute, query
from models import GameForm, LoginForm, RegisterForm

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-game-shop")
app.config["WTF_CSRF_TIME_LIMIT"] = None
csrf = CSRFProtect(app)  

@app.context_processor
def inject_user():
    user = None
    if session.get("user_id"):
        rows = query("SELECT id, email, display_name, role FROM users WHERE id = %s",
                     (session["user_id"],))
        user = rows[0] if rows else None
    return {"current_user": user, "cart": session.get("cart", {})}


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Требуется вход в систему", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    """Главная: топ-6 игр."""
    games = query("""
        SELECT g.*, ge.name AS genre FROM games g
        JOIN genres ge ON ge.id = g.genre_id
        ORDER BY g.id DESC LIMIT 6
    """)
    return render_template("index.html", games=games)


@app.route("/catalog")
def catalog():
    """Каталог с поиском, фильтром по жанру и пагинацией."""
    q = request.args.get("q", "").strip()
    genre = request.args.get("genre", type=int)
    page_str = request.args.get("page", "1")
    try:
        page = int(page_str)
    except ValueError:
        page = 1
    page = max(page, 1)
    per_page = 6

    where, params = [], []
    if q:
        where.append("g.title ILIKE %s")
        params.append(f"%{q}%")
    if genre:
        where.append("g.genre_id = %s")
        params.append(genre)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    total = query(f"SELECT COUNT(*) AS c FROM games g {where_sql}", params)[0]["c"]
    pages = max((total + per_page - 1) // per_page, 1)

    games = query(f"""
        SELECT g.*, ge.name AS genre FROM games g
        JOIN genres ge ON ge.id = g.genre_id
        {where_sql}
        ORDER BY g.id DESC
        LIMIT %s OFFSET %s
    """, params + [per_page, (page - 1) * per_page])

    genres = query("SELECT * FROM genres ORDER BY name")
    return render_template("catalog.html", games=games, genres=genres,
                           q=q, genre=genre, page=page, pages=pages, total=total)


@app.route("/game/<int:game_id>")
def game_detail(game_id):
    rows = query("""
        SELECT g.*, ge.name AS genre FROM games g
        JOIN genres ge ON ge.id = g.genre_id WHERE g.id = %s
    """, (game_id,))
    if not rows:
        abort(404)
    return render_template("game.html", game=rows[0])


@app.route("/cart/add/<int:game_id>", methods=["POST"])
def cart_add(game_id):
    cart = session.get("cart", {})
    cart[str(game_id)] = 1
    session["cart"] = cart
    flash("Игра добавлена в корзину", "success")
    return redirect(request.referrer or url_for("catalog"))


@app.route("/cart/remove/<int:game_id>", methods=["POST"])
def cart_remove(game_id):
    cart = session.get("cart", {})
    cart.pop(str(game_id), None)
    session["cart"] = cart
    return redirect(url_for("cart_view"))


@app.route("/cart")
def cart_view():
    cart = session.get("cart", {})
    games = []
    total = Decimal("0")
    if cart:
        rows = query("SELECT * FROM games WHERE id = ANY(%s)",
                     (list(map(int, cart.keys())),))
        for g in rows:
            total += g["price"]
            games.append(g)
    return render_template("cart.html", games=games, total=total)


@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    from db import get_connection
    
    cart = session.get("cart", {})
    if not cart:
        flash("Корзина пуста", "error")
        return redirect(url_for("catalog"))
        
    rows = query("SELECT id, price FROM games WHERE id = ANY(%s)",
                 (list(map(int, cart.keys())),))
    total = sum((g["price"] for g in rows), Decimal("0"))
    
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO orders (user_id, total) VALUES (%s, %s) RETURNING id",
                    (session["user_id"], total)
                )
                order_id = cur.fetchone()[0]
                
                for g in rows:
                    cur.execute(
                        "INSERT INTO order_items (order_id, game_id, price) VALUES (%s, %s, %s)",
                        (order_id, g["id"], g["price"])
                    )
    finally:
        conn.close()
        
    session["cart"] = {}
    flash(f"Заказ №{order_id} оформлен!", "success")
    return redirect(url_for("profile"))

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        exists = query("SELECT id FROM users WHERE email = %s", (form.email.data.lower(),))
        if exists:
            flash("Пользователь с таким email уже существует", "error")
        else:
            execute(
                "INSERT INTO users (email, password_hash, display_name) VALUES (%s, %s, %s)",
                (form.email.data.lower(),
                 generate_password_hash(form.password.data),
                 form.display_name.data),
            )
            flash("Регистрация успешна, войдите", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        rows = query("SELECT * FROM users WHERE email = %s", (form.email.data.lower(),))
        if rows and check_password_hash(rows[0]["password_hash"], form.password.data):
            session["user_id"] = rows[0]["id"]
            session["role"] = rows[0]["role"]
            flash(f"Добро пожаловать, {rows[0]['display_name']}!", "success")
            return redirect(request.args.get("next") or url_for("index"))
        flash("Неверный email или пароль", "error")
    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Вы вышли из системы", "success")
    return redirect(url_for("index"))


@app.route("/profile")
@login_required
def profile():
    orders = query("""
        SELECT o.id, o.total, o.status, o.created_at,
               COUNT(oi.id) AS items_count
        FROM orders o LEFT JOIN order_items oi ON oi.order_id = o.id
        WHERE o.user_id = %s
        GROUP BY o.id ORDER BY o.created_at DESC
    """, (session["user_id"],))
    return render_template("profile.html", orders=orders)


@app.route("/admin")
@admin_required
def admin_dashboard():
    games = query("""
        SELECT g.*, ge.name AS genre FROM games g
        JOIN genres ge ON ge.id = g.genre_id ORDER BY g.id
    """)
    stats = {
        "games": query("SELECT COUNT(*) AS c FROM games")[0]["c"],
        "users": query("SELECT COUNT(*) AS c FROM users")[0]["c"],
        "orders": query("SELECT COUNT(*) AS c FROM orders")[0]["c"],
    }
    return render_template("admin/dashboard.html", games=games, stats=stats)


def _genre_choices():
    return [(g["id"], g["name"]) for g in query("SELECT id, name FROM genres ORDER BY name")]


@app.route("/admin/games/new", methods=["GET", "POST"])
@admin_required
def admin_game_create():
    form = GameForm()
    form.genre_id.choices = _genre_choices()
    if form.validate_on_submit():
        execute("""
            INSERT INTO games (title, description, price, genre_id, developer,
                               release_year, image_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (form.title.data, form.description.data, form.price.data,
              form.genre_id.data, form.developer.data,
              form.release_year.data or None, form.image_url.data or None))
        flash("Игра добавлена", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/game_form.html", form=form, mode="create")


@app.route("/admin/games/<int:game_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_game_edit(game_id):
    rows = query("SELECT * FROM games WHERE id = %s", (game_id,))
    if not rows:
        abort(404)
    game = rows[0]
    form = GameForm(data=game)
    form.genre_id.choices = _genre_choices()
    if form.validate_on_submit():
        execute("""
            UPDATE games SET title=%s, description=%s, price=%s, genre_id=%s,
                             developer=%s, release_year=%s, image_url=%s
            WHERE id=%s
        """, (form.title.data, form.description.data, form.price.data,
              form.genre_id.data, form.developer.data,
              form.release_year.data or None, form.image_url.data or None,
              game_id))
        flash("Игра обновлена", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/game_form.html", form=form, mode="edit")


@app.route("/admin/games/<int:game_id>/delete", methods=["POST"])
@admin_required
def admin_game_delete(game_id):
    execute("DELETE FROM games WHERE id = %s", (game_id,))
    flash("Игра удалена", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
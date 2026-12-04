"""Модели и формы магазина игр."""

from flask_wtf import FlaskForm
from wtforms import (DecimalField, IntegerField, PasswordField,
                     SelectField, StringField, TextAreaField)
from wtforms.validators import (DataRequired, EqualTo, Length,
                                NumberRange, Optional, Regexp)

email_regex = Regexp(r'^[^@]+@[^@]+\.[^@]+$', message="Некорректный формат email")


class RegisterForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), email_regex, Length(max=120)])
    display_name = StringField("Отображаемое имя", validators=[DataRequired(), Length(2, 80)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6, max=128)])
    confirm = PasswordField("Повторите пароль",
                            validators=[DataRequired(), EqualTo("password", "Пароли не совпадают")])


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), email_regex])
    password = PasswordField("Пароль", validators=[DataRequired()])


class GameForm(FlaskForm):
    """Создание/редактирование игры — основа CRUD."""
    title = StringField("Название", validators=[DataRequired(), Length(1, 150)])
    description = TextAreaField("Описание", validators=[DataRequired(), Length(1, 5000)])
    price = DecimalField("Цена, ₽", validators=[DataRequired(), NumberRange(min=0, max=999999)],
                         places=2)
    genre_id = SelectField("Жанр", coerce=int, validators=[DataRequired()])
    developer = StringField("Разработчик", validators=[DataRequired(), Length(1, 120)])
    release_year = IntegerField("Год выхода",
                                validators=[Optional(), NumberRange(min=1980, max=2100)])
    image_url = StringField("Ссылка на изображение",
                            validators=[Optional(), Length(max=300)])
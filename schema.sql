-- Пользователи: роль user/admin, пароль хранится хешем
CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    email         VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name  VARCHAR(80)  NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'user'
                  CHECK (role IN ('user', 'admin')),
    created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Жанры: справочник 
CREATE TABLE genres (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(60) UNIQUE NOT NULL
);

-- Игры
CREATE TABLE games (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    price       NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    genre_id    INTEGER NOT NULL REFERENCES genres(id),
    developer   VARCHAR(120) NOT NULL,
    release_year INTEGER CHECK (release_year BETWEEN 1980 AND 2100),
    image_url   VARCHAR(300),
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_games_title  ON games (title);
CREATE INDEX idx_games_genre  ON games (genre_id);

-- Заказы 
CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    total      NUMERIC(10, 2) NOT NULL,
    status     VARCHAR(20) NOT NULL DEFAULT 'Новый'
               CHECK (status IN ('Новый', 'Оплачен', 'Отменён')),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Позиции заказа
CREATE TABLE order_items (
    id       SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    game_id  INTEGER NOT NULL REFERENCES games(id),
    price    NUMERIC(10, 2) NOT NULL
);
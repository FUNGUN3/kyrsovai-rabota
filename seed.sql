INSERT INTO genres (name) VALUES
('Экшен'), ('RPG'), ('Стратегия'), ('Инди'), ('Хоррор');

INSERT INTO games (title, description, price, genre_id, developer, release_year) VALUES
('The Witcher 3', 'Фэнтезийная RPG про Геральта из Ривии.', 1999.00, 2, 'CD Projekt Red', 2015),
('Cyberpunk 2077', 'RPG в открытом мире Найт-Сити.', 2499.00, 2, 'CD Projekt Red', 2020),
('Portal 2', 'Головоломка с порталами.', 499.00, 4, 'Valve', 2011),
('Total War: Rome II', 'Глобальная стратегия про Древний Рим.', 1299.00, 3, 'Creative Assembly', 2013),
('Doom Eternal', 'Динамичный шутер против демонов.', 1599.00, 1, 'id Software', 2020),
('Phasmophobia', 'Кооперативный хоррор с призраками.', 899.00, 5, 'Kinetic Games', 2020),
('Hades', 'Roguelike про побег из подземного царства.', 1099.00, 4, 'Supergiant Games', 2020),
('Civilization VI', 'Пошаговая стратегия развития цивилизации.', 1799.00, 3, 'Firaxis Games', 2016);

-- Админ: логин admin@shop.local / пароль admin123
INSERT INTO users (email, password_hash, display_name, role) VALUES
('admin@shop.local',
 'scrypt:32768:8:1$3oFC34NCue0eGkdX$4bb13176f2cc69b0a358d106f7eee8c604933380484c3d1e0c7e560b52625318cab267ea47d4753378e407b9a59cc6903d002f310accaa1a3b12090b5fbd9c7f',
 'Администратор', 'admin');
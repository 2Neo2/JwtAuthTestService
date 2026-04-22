## Система разграничения прав доступа

### Модели

- **Role** – роли пользователей (admin, manager, user, guest).
- **BusinessElement** – ресурсы приложения (users, products, orders, access_rules).
- **AccessRolesRules** – матрица прав для каждой пары (роль, элемент). Содержит поля:
  - `read_permission` – чтение своих объектов
  - `read_all_permission` – чтение любых объектов
  - `create_permission` – создание
  - `update_permission` – изменение своих
  - `update_all_permission` – изменение любых
  - `delete_permission` – удаление своих
  - `delete_all_permission` – удаление любых

### Логика проверки доступа

1. Пользователь аутентифицируется по JWT.
2. Для запрашиваемого действия (create/read/update/delete) и бизнес-элемента (например, `products`) ищется правило для роли пользователя.
3. Если объект имеет владельца (`owner_id`), то проверяется:
   - для своих объектов – соответствующее `*_permission`
   - для чужих – `*_all_permission`
4. При отсутствии прав возвращается `403 Forbidden`, при отсутствии аутентификации – `401`.

### API для управления правилами (только администратор)

- `GET /admin/permissions/` – список правил
- `POST /admin/permissions/` – создание
- `GET /admin/permissions/{id}/` – детали
- `PUT/PATCH /admin/permissions/{id}/` – обновление
- `DELETE /admin/permissions/{id}/` – удаление

### Mock-объекты (демонстрация)

- `GET /mock/products/` – возвращает список товаров с учётом прав
- `POST /mock/products/` – создаёт товар (требуется `create_permission`)
- `GET /mock/products/{id}/` – детали товара (проверка read)
- `PUT /mock/products/{id}/` – обновление (проверка update)
- `DELETE /mock/products/{id}/` – удаление (проверка delete)

### Тестовые данные

При запуске команды `make installation` создаются роли, элементы, правила и пользователи. Правила настроены так, что:
- **admin** – все права на все элементы.
- **manager** – полный доступ к products и orders (кроме удаления чужих).
- **user** – может CRUD свои products, CR (без удаления) свои orders.
- **guest** – только чтение всех products.

### Аутентификация

Сделал дополнительно 2фа
Также к проекту можно подключить Docker, log_viwer в дальнейшем

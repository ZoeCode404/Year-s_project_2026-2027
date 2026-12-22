## HSP Predictor v.1.0
### Сервис по предсказанию параметров растворимости Хансена.

Данный сервис позволяет получить параметры растворимости Хансена при помощи SMILES-формулы.

__Прежде, чем запустить, Вам необходимо:__
1. Установить все зависимости, находящиеся в файле requirements.txt, при помощи команды `pip install -r requirements.txt`
2. Создать .env файл, в котором будет хранится SECRET_KEY для создания JWT-токенов. Откройте терминал в папке проекта и введите `echo "JWT_SECRET=$(openssl rand -hex 32)" > .env` (Вы можете придумать ключ самостоятельно и вписать его в файл .env). 
3. Необходимо создать таблицы при помощи Alembic. В командной строке введите `alembic upgread head`.
4. При помощи команды `uvicorn app.main:app --reload --env-file .env` запустите сервис

__В случае, если Вам необходимо запустить сервис в контейенере, то необходимо:__
1. Создать .env файл, содержащий SECRET_KEY.
2. В корне проекта запустить терминал и вести команду `docker compose up -d --build`

При успешном запуске, документация находится по следующему адресу: `http://127.0.0.1:8000/docs`<br>
Следующие эндпоинты позволяют получить:<br>
1. __GET /info__ - информацию о сервисе (наименование, версию, краткое описание,    используемую модель, автора)<br>
__Пример curl-запроса:__ `curl -X 'GET' 'http://127.0.0.1:8000/info' -H 'accept: */*'`<br>
__Ожидаемый ответ:__ 	
```
{
  "service": "HSP Predictor",
  "version": "1.0",
  "description": "Сервис позволяет получить параметры растворимости Хансена. Пользователю необходимо внести SMILES-формулу соединения и в результате получить дисперсионную, полярную и водородную компонеты",
  "model": "kNeighborsRegressor, работающий на молекулярных дескрипторах RDKit",
  "author": "Смелов Д.С."
}
```
2. __GET /health__ - проверка работоспособности сервиса (отправляет запрос в базу данных для проверки ее работы)<br>
__Пример curl-запроса:__ `curl -X 'GET' 'http://127.0.0.1:8000/health' -H 'accept: */*'`<br>
__Ожидаемый ответ:__ 
```
{
  "db_status": "ok"
}
```
3. __POST /users__ - создание пользователя в системе<br>
__Пример curl-запроса:__ 
```
curl -X 'POST' \
  'http://127.0.0.1:8000/users' \
  -H 'Content-Type: application/json' \
  -d '{
  "email": "user@example.com",
  "name": "string",
  "password": "string"
}'
```
__Ожидаемый ответ:__
```
{
  "id": 0,
  "email": "string",
  "name": "string"
}
```

4. __POST /user/{uid}__ - получение информации о пользователе (уникальный номер в базе данныхб, email, name)
__Пример curl-запроса:__ 
```
curl -X 'GET' \
  'http://127.0.0.1:8000/users/1' \
  -H 'accept: */*'
```
__Ожидаемый ответ:__
```
{
  "id": 0,
  "email": "string",
  "name": "string"
}
```
5. __PATCH /users/{uid}__ - изменение имени пользователя<br>
__Пример curl-запроса:__ 
```
curl -X 'PATCH' \
  'http://127.0.0.1:8000/users/1' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "name": "super"
}'
```
__Ожидаемый ответ:__<br>
```
{
  "id": 0,
  "email": "string",
  "name": "string"
}
```
6. __POST /login__ - получение JWT-токена<br>
__Пример curl-запроса:__
```
curl -X 'POST' \
  'http://127.0.0.1:8000/login' \
  -H 'accept: */*' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'grant_type=password&username=admin%40mail.com&password=admin1234&scope=&client_id=string&client_secret=********'
```
__Ожидаемый ответ:__<br>
```
{
  "access_token": "string",
  "token_type": "bearer"
}
```
7. __POST /prediction__ - предсказание параметров растворимости Хансена
__Пример curl-запроса:__
```
curl -X 'POST' \
  'http://127.0.0.1:8000/predict' \
  -H 'accept: */*' \
  -H 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbkBtYWlsLmNvbSIsImV4cCI6MTc5Nzk1NjI3NH0.tdzACLM5GFbAeZDJYHj_zIAj5JMLxjupfY8TNruOcFQ' \
  -H 'Content-Type: application/json' \
  -d '{
  "smiles": "CCO"
}'
```
__Ожидаемый ответ:__<br>
```
{
  "prediction_id": 0,
  "smiles": "string",
  "hsp": {
    "delta_D": 0,
    "delta_P": 0,
    "delta_H": 0
  }
}
```
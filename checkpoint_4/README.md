## HSP Predictor v.1.0
### Сервис по предсказанию параметров растворимости Хансена

Данный сервис позволяет получить параметры растворимости Хансена при помощи SMILES-формулы.

__Модель и используемые данные__<br>
Для предсказания параметров растворимости Хансена сервис использует kNeighborsRegressor: получая на вход SMILES-формулу соединения, модель расчитывает молекулярные дескрипторы при помощи библиотеки RDKit. На основе полученных признаков происходит предсказывание дисперсионной, полярной и водородной компоненты.<br>
В качетсве обучающего датасета были использованны данные, находящиеся на сайте [Hansen Solubility Parameters](https://www.stevenabbott.co.uk/practical-solubility/hsp-basics.php).<br>
Модель, а также данные, необходимые для ее функционирования, хранятся в файле ml_models.pkl в папке проекта.

__ВАЖНО:__ в файле .env содержится переменная окружения JWT_SECRET, которая необходима для создания JWT-токенов. Данный файл __не передается__ вместе с проектом, поэтому Вам необходимо выполнить действия, указанные ниже.

__Прежде, чем запустить сервис с папки проекта, Вам необходимо:__
1. Установить интрепретатор Python версии 3.13, после чего создать и активировать окружение при помощи команды:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
2. Установить все зависимости, находящиеся в файле requirements.txt, при помощи команды `pip install -r requirements.txt`.
3. Создать .env файл, в котором будет хранится JWT_SECRET, для создания JWT-токенов. Откройте терминал в папке проекта и введите `echo "JWT_SECRET=$(openssl rand -hex 32)" > .env` (Вы можете придумать ключ самостоятельно и вписать его в файл .env).
4. Установить docker версии 29.9.3 и Docker Desktop. Запустите контейнер при помощи команды:
```bash
docker run -d --name pg -e POSTGRES_PASSWORD=pass \
    -e POSTGRES_DB=app -p 5432:5432 postgres:16
```
5. Необходимо создать таблицы при помощи Alembic. В командной строке введите `alembic upgrade head`
6. При помощи команды `uvicorn app.main:app --env-file .env` запустите сервис.

__В случае, если Вам необходимо запустить сервис в контейнере, то необходимо:__
1. Создать .env файл, содержащий JWT_SECRET.
2. В корне проекта запустить терминал и вести команду `docker compose up -d --build` (миграции применяться автоматически за счет файла entrypoint.sh)

При успешном запуске, документация будет находится по следующему адресу: `http://127.0.0.1:8000/docs`<br>
Следующие эндпоинты позволяют получить:<br>
1. __GET /info__ - информацию о сервисе (наименование, версию, краткое описание,    используемую модель, автора)<br>

__Пример curl-запроса:__<br>
`curl -X 'GET' 'http://127.0.0.1:8000/info' -H 'accept: */*'`<br>

__Ожидаемый ответ:__ 	
```JSON
{
  "service": "HSP Predictor",
  "version": "1.0",
  "description": "Сервис позволяет получить параметры растворимости Хансена. Пользователю необходимо ввести SMILES-формулу соединения и в результате получить дисперсионную, полярную и водородную компонеты",
  "model": "kNeighborsRegressor, работающий на молекулярных дескрипторах RDKit",
  "author": "Смелов Д.С."
}
```
2. __GET /health__ - проверка работоспособности сервиса (отправляет запрос в базу данных для проверки ее работы)<br>

__Пример curl-запроса:__<br> `curl -X 'GET' 'http://127.0.0.1:8000/health' -H 'accept: */*'`<br>

__Ожидаемый ответ:__ 
```JSON
{
  "db_status": "ok"
}
```
3. __POST /users__ - создание пользователя в системе

__Пример curl-запроса:__ 
```bash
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
```JSON
{
  "id": 1,
  "email": "user@example.com",
  "name": "string"
}
```

4. __GET /users/{uid}__ - получение информации о пользователе (уникальный номер в базе данных, email, name)

__Пример curl-запроса:__ 
```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/users/1' \
  -H 'accept: */*'
```
__Ожидаемый ответ:__
```JSON
{
  "id": 1,
  "email": "user@example.com",
  "name": "string"
}
```
5. __PATCH /users/{uid}__ - изменение имени пользователя

__Пример curl-запроса:__ 
```bash
curl -X 'PATCH' \
  'http://127.0.0.1:8000/users/1' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "name": "super"
}'
```
__Ожидаемый ответ:__
```JSON
{
  "id": 1,
  "email": "user@example.com",
  "name": "super"
}
```
6. __POST /login__ - получение JWT-токена. Для его получения необходимо, чтобы пользователь находился в таблице users. Внизу описан порядок curl-запрос для получения токена

__Пример curl-запроса:__
```bash
#1.Создание пользователя
curl -X 'POST' \
  'http://127.0.0.1:8000/users' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "email": "test@example.com",
  "name": "test",
  "password": "test"
}'
#2.Запрос на получение JWT-токена
curl -X 'POST' \
  'http://127.0.0.1:8000/login' \
  -H 'accept: */*' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'grant_type=password&username=test%40example.com&password=test'
```
__Ожидаемый ответ:__
```JSON
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiZXhwIjoxNzk4MDQ2MzkzfQ.SrY5fh-Cf_D4N1OAkz5aTfl2J-58izeq4yP_AX8hf0M",
  "token_type": "bearer"
}
```
7. __POST /predict__ - предсказание параметров растворимости Хансена. После предсказания данные сохраняются в таблице predictions

__Пример curl-запроса:__
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/predict' \
  -H 'accept: */*' \
  -H 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiZXhwIjoxNzk4MDQ2MzkzfQ.SrY5fh-Cf_D4N1OAkz5aTfl2J-58izeq4yP_AX8hf0M' \
  -H 'Content-Type: application/json' \
  -d '{
  "smiles": "CCO"
}'
```
__Ожидаемый ответ:__
```JSON
{
  "prediction_id": 1,
  "smiles": "CCO",
  "hsp": {
    "delta_D": 15.8,
    "delta_P": 8.8,
    "delta_H": 19.4
  }
}
```
В случае, если пользователя нет в базе данных, был отправлен неверный/просроченный токен сервер выдаст ошибку 401 со следующим ответом:
```JSON
{
  "detail": "Not authenticated"
}
```
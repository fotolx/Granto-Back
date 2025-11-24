# Granto-Back

Подготовка библиотек для проекта:
```
pip install -r requirements.txt
```
Переименовать файл env_example в .env и заполнить соответствующие поля.

Для развертывания бекэнда в папке с manage.py следует выполнить команды:
```
python3 manage.py makemigrations
python3 manage.py migrate
```
Или запустить файл ```syncdb```

Для создания суперпользователя выполнить команду:
```
python manage.py createsuperuser
```

Запускаем сервер:
```
python manage.py runserver
```
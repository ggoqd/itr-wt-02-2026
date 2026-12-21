# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

Первая сборка:
![alt text](images/image.png)

После изменения main.py:
![alt text](images/image-1.png)

![alt text](images/image-2.png)

![alt text](images/image-3.png)

В `pyproject.toml` добавлено `ignore = ["EXE002"]` (новых зависимостей нет). Причина: файлы с Windows-диска монтируются в Docker как исполняемые, и ruff выдаёт по ним ложные ошибки EXE002.
# itr-wt-02-2026
Тесты:

![alt text](image.png)

![alt text](image-1.png)

Строка, которую 100 % покрытие не защищает: `UUID.random()` в `create_user_command.py`. Заменил её на константный UUID, тесты прошли (25 passed), покрытие осталось 100 %. Покрытие фиксирует только то, что строка выполнилась, а не то, что результат правильный.

 Сами тесты для репо юзеров и поломка для каждого: 

![alt text](image-2.png)

![alt text](image-4.png)

![alt text](image-3.png)

![alt text](image-5.png)

![alt text](image-6.png)

![alt text](image-7.png)
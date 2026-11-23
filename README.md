# IBUY — сайт ресейл-магазина

**resale × buyer.** Вещи под заказ и в наличии из Китая и Южной Кореи.
Telegram: [@IBUYrussia](https://t.me/IBUYrussia) · консультант [@IBUYadministrator](https://t.me/IBUYadministrator).

Стек: **Django 5.2** (Python 3.12+) · **Vite** (сборка CSS/JS) · SQLite в разработке, PostgreSQL на продакшене.

## Быстрый старт

```bash
# 1. Python-окружение
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # DJANGO_DEBUG=1 для разработки

# 2. База и демо-данные (вещи из постов канала, FAQ) и их фото из канала
python manage.py migrate
python manage.py seed_demo
python manage.py import_tg_photos
python manage.py createsuperuser

# 3. Запуск
python manage.py runserver      # http://127.0.0.1:8000, админка — /admin/
```

Фронтенд уже собран в `static/dist/`. Если меняете файлы в `frontend/src/`:

```bash
cd frontend && npm install
npm run watch                   # пересборка при изменениях (или npm run build)
```

## Что есть на сайте

| Раздел | Адрес | Что делает |
|---|---|---|
| Главная | `/` | логотип-штрихкод как на визитке, бегущая строка брендов, новинки, услуги, этапы заказа, FAQ, QR-коды |
| Наличие | `/catalog/`, `/catalog/<категория>/` | фильтры (категория, бренд, размер, цена, скидка, новое), поиск, сортировка, страницы |
| Бренды | `/brands/`, `/brands/<бренд>/` | список А–Я и каталог бренда |
| Товар | `/item/<slug>/` | галерея, шкала состояния 10/10, выбор размера, «в корзину», «заказать в telegram», ссылка на пост |
| Под заказ | `/order/` | заявка «привезти вещь» с фото |
| Продать | `/sell/` | заявка на выкуп / реализацию |
| Корзина и заказ | `/cart/`, `/checkout/` | корзина-шторка, оформление, страница «заказ принят» |
| Инфо | `/faq/`, `/delivery/`, `/about/`, `/contacts/`, `/size-guide/`, `/legal/…` | |
| SEO | `/sitemap.xml`, `/robots.txt` | плюс Open Graph и schema.org Product на карточках |

## Как работают заказы

1. Покупатель кладёт вещи в корзину и оформляет заказ (имя, телефон, Telegram, доставка).
2. Заказ сохраняется в админке (**Заказы**), остаток списывается, вещь получает статус «продано».
3. Бот присылает уведомление в Telegram — задайте `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID` в `.env`.
   Без них уведомление просто пишется в лог сервера.
4. Консультант связывается с покупателем, подтверждает и присылает реквизиты.

Заявки «под заказ» и «продать» приходят так же и лежат в админке в разделе **Заявки**.

## Админка: как добавить вещь

**Каталог → Товары → Добавить**: бренд, название, категория, цена (старая цена — для скидки),
состояние (например `9.5`) или «новая вещь», номер поста в канале, размеры с остатком, фото.
Пока фото нет, на сайте показывается технический эскиз вещи.

**Фото из Telegram.** Если у товара заполнен «номер поста в канале», команда
`python manage.py import_tg_photos` сама скачает фото этого поста (альбом целиком,
без видео) и прикрепит их к товару. Повторный запуск трогает только товары без фото;
`--force` перезагружает все, `--post 1713` — один пост. Проданное отмечается действием
«Отметить как проданные» или автоматически после заказа.

## Структура

```
config/            настройки Django, urls
apps/shop/         бренды, категории, товары, размеры, фото; каталог; seed_demo
apps/cart/         корзина в сессии
apps/orders/       заказы, оформление, уведомления в Telegram
apps/leads/        заявки «под заказ» и «продать»
apps/pages/        главная, FAQ, инфо-страницы, sitemap, robots
templates/         шаблоны
frontend/src/      исходники стилей и скриптов (Vite) → static/dist/
docs/              анимации, план работ
```

## Тесты

```bash
DJANGO_DEBUG=1 python manage.py test apps
```

## Продакшен (кратко)

```bash
DJANGO_DEBUG=0 DJANGO_SECRET_KEY=<длинный-случайный-ключ> DJANGO_ALLOWED_HOSTS=ibuyrussia.ru \
DATABASE_URL=postgres://… python manage.py collectstatic --noinput && python manage.py migrate
gunicorn config.wsgi --bind 0.0.0.0:8000
```

Статику раздаёт WhiteNoise; медиа (`/media/`, фото товаров) — веб-сервер (nginx) или объектное хранилище.
Включите HTTPS на хостинге; после этого можно добавить `SECURE_SSL_REDIRECT` и HSTS.

# IBUY-site — заметки для работы над проектом

Ресейл-магазин IBUY (дизайнерская и архивная одежда, привоз из Китая и Кореи).
Собственного мерча пока нет — раздел мерча убран по просьбе владельца (модель Collection есть в истории git).
Сайт на русском языке. Подробности — README.md, план — docs/ROADMAP.md, анимации — docs/ANIMATIONS.md.

## Команды
- Запуск: `. .venv/bin/activate && DJANGO_DEBUG=1 python manage.py runserver`
- Тесты: `DJANGO_DEBUG=1 python manage.py test apps`
- Фронтенд: `cd frontend && npm run build` (результат коммитим в `static/dist/` — сайт должен работать без Node)
- Демо-данные: `python manage.py seed_demo [--reset]`, фото к ним: `python manage.py import_tg_photos`
  (фото лежат в `media/`, он в .gitignore — на сервере команду запускают заново)

## Правила
- Две темы (тёмная по умолчанию и светлая, `data-theme="light"`): цвета страницы — только через
  `--bg`, `--fg`, `--surface`, `--surface-2`, `--muted`, `--line`, `--accent-text`; `--black`/`--mint` постоянны
  (чёрный — «чернила» на мятных блоках и кнопках).
- Фирменный стиль: только токены из `frontend/src/styles/tokens.css` (мятный `--mint`, чёрный `--black`;
  шрифты Unbounded / Inter / IBM Plex Mono). Подписи по углам секций (`.corners`), таблицы через «|».
- Тексты интерфейса — строчными, как в канале и брендбуке; заголовки — Unbounded капсом.
- Иконки — SVG из `templates/partials/sprite.html`, без эмодзи.
- Анимации — только через `data-animate` и реестр `frontend/src/js/motion/` с учётом `prefers-reduced-motion`.
- Всё должно работать без JS (формы — обычные POST), JS — улучшение.
- Не выдумывать факты о бизнесе (сроки, гарантии, цифры): если неизвестно — пометка `TODO(IBUY)`.
- Цены — целые рубли (`PositiveIntegerField`), формат — фильтр `|rub`.
- Товар бывает «в наличии» (`kind=stock`, остаток списывается) и «под заказ» (`kind=order`, раздел `/preorder/`,
  цена без доставки, остаток не списывается). `Product.objects.available()` — только наличие, `preorder()` — под заказ.

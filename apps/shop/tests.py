from django.test import TestCase
from django.urls import reverse

from apps.leads.models import Lead
from apps.orders.models import Order
from apps.shop.models import Brand, Category, Product, Variant


class ShopFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(name="Обувь", sketch="shoe")
        cls.brand = Brand.objects.create(name="Saint Laurent")
        cls.p1 = Product.objects.create(title="Sneakers", brand=cls.brand, category=cls.cat, price=24990,
                                        old_price=29990, condition="9.5")
        cls.v1 = Variant.objects.create(product=cls.p1, size="44 (29 см)", stock=1)
        cls.p2 = Product.objects.create(title="Тестовая куртка", category=cls.cat, price=5000, is_new=True)
        cls.v2 = Variant.objects.create(product=cls.p2, size="M", stock=2)
        cls.sold = Product.objects.create(title="Sold", category=cls.cat, price=1, status=Product.Status.SOLD)

    def test_slug_and_title(self):
        self.assertEqual(self.p1.slug, "saint-laurent-sneakers")
        self.assertEqual(self.p2.slug, "testovaya-kurtka")
        self.assertEqual(self.p1.discount, 17)

    def test_pages_render(self):
        for name, args in [("pages:home", []), ("shop:catalog", []), ("shop:brands", []),
                           ("leads:order", []), ("leads:sell", []), ("pages:faq", []), ("pages:delivery", []),
                           ("pages:size_guide", []), ("cart:detail", []), ("shop:product", [self.p1.slug])]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)
        self.assertEqual(self.client.get("/does-not-exist/").status_code, 404)

    def test_catalog_filters(self):
        url = reverse("shop:catalog")
        r = self.client.get(url, {"brand": "saint-laurent"})
        self.assertEqual(list(r.context["products"]), [self.p1])
        r = self.client.get(url, {"sort": "cheap"})
        self.assertEqual(list(r.context["products"]), [self.p2, self.p1])
        r = self.client.get(url, {"sale": "1"})
        self.assertEqual(list(r.context["products"]), [self.p1])
        r = self.client.get(url, {"q": "куртка"})
        self.assertEqual(list(r.context["products"]), [self.p2])
        self.assertNotIn(self.sold, r.context["products"])

    def test_cart_respects_stock(self):
        add = reverse("cart:add")
        self.client.post(add, {"variant": self.v1.pk})
        r = self.client.post(add, {"variant": self.v1.pk}, HTTP_X_REQUESTED_WITH="fetch")
        self.assertFalse(r.json()["ok"])
        self.assertEqual(r.json()["count"], 1)

    def test_checkout_creates_order_and_sells_item(self):
        self.client.post(reverse("cart:add"), {"variant": self.v1.pk})
        r = self.client.post(reverse("orders:checkout"), {
            "name": "Тест", "phone": "+7 900 123-45-67", "telegram": "@test_user",
            "delivery": "cdek", "city": "Москва", "address": "ПВЗ", "agree": "on",
        })
        order = Order.objects.get()
        self.assertRedirects(r, order.get_absolute_url())
        self.assertEqual(order.total, 24990)
        self.assertEqual(order.telegram, "test_user")
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.status, Product.Status.SOLD)
        self.assertEqual(self.client.session.get("cart"), {})

    def test_checkout_validation(self):
        self.client.post(reverse("cart:add"), {"variant": self.v2.pk})
        r = self.client.post(reverse("orders:checkout"), {"name": "Т", "phone": "123", "delivery": "cdek"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(set(r.context["form"].errors), {"phone", "agree", "city", "address"})
        self.assertFalse(Order.objects.exists())

    def test_lead_form(self):
        r = self.client.post(reverse("leads:sell"), {
            "item": "Chrome Hearts cap", "name": "Аня", "contact": "@anya", "agree": "on",
        })
        self.assertRedirects(r, reverse("leads:sell") + "?sent=1")
        self.assertEqual(Lead.objects.get().kind, Lead.Kind.SELL)


class TelegramParseTests(TestCase):
    def test_parse_page_collects_album_photos(self):
        from apps.shop.management.commands.import_tg_photos import parse_page

        html = (
            '<div class="tgme_widget_message_wrap js-widget_message_wrap"><div data-post="IBUYrussia/10">'
            '<a class="tgme_widget_message_photo_wrap grouped_media_wrap" style="width:1px;background-image:url(\'https://cdn1.telesco.pe/file/a.jpg\')"></a>'
            '<a class="tgme_widget_message_photo_wrap grouped_media_wrap" style="background-image:url(\'https://cdn1.telesco.pe/file/b.jpg\')"></a>'
            '<a class="tgme_widget_message_video_player" style="background-image:url(\'https://cdn1.telesco.pe/file/v.jpg\')"></a>'
            '</div></div>'
            '<div class="tgme_widget_message_wrap js-widget_message_wrap"><div data-post="IBUYrussia/11">текст</div></div>'
        )
        photos, ids = parse_page(html, "IBUYrussia")
        self.assertEqual(photos, {10: ["https://cdn1.telesco.pe/file/a.jpg", "https://cdn1.telesco.pe/file/b.jpg"]})
        self.assertEqual(ids, {10, 11})


class TelegramAdminImportTests(TestCase):
    POST = (
        "Saint Laurent Sneakers\n\n• Размер: 44 (29 см)\n• Состояние: 9.5/10, полный комплект с пыльником\n"
        "• Цена: 29.990 ₽ -> 24.990 ₽\n\n🛒 ПОЛНОЕ НАЛИЧИЕ 🛒\n#наличие ✔️"
    )

    def test_parse_text(self):
        from decimal import Decimal

        from apps.shop.telegram import parse_text

        d = parse_text(self.POST)
        self.assertEqual((d["title"], d["size"], d["price"], d["old_price"]), ("Saint Laurent Sneakers", "44 (29 см)", 24990, 29990))
        self.assertEqual((d["condition"], d["condition_note"], d["category"]), (Decimal("9.5"), "полный комплект с пыльником", "Обувь"))
        new = parse_text("Shark Tail Bracelet\n- Два цвета\n• Размер: One Size\n• Состояние: Новое\n• Цена: 999 ₽")
        self.assertTrue(new["is_new"])
        self.assertEqual((new["sketch"], new["description"], new["price"]), ("bracelet", "Два цвета", 999))

    def test_admin_creates_product_from_post(self):
        from unittest import mock

        from django.contrib.auth.models import User

        from apps.shop.telegram import Post

        User.objects.create_superuser("admin", "a@example.com", "pass")
        self.client.login(username="admin", password="pass")
        Category.objects.create(name="Обувь", sketch="shoe")
        Brand.objects.create(name="Saint Laurent")
        with mock.patch("apps.shop.admin.collect", return_value={1718: Post(1718, self.POST, [])}):
            r = self.client.post(reverse("admin:shop_product_from_tg"), {"post": "https://t.me/IBUYrussia/1718"})
        p = Product.objects.get(tg_post_id=1718)
        self.assertRedirects(r, reverse("admin:shop_product_change", args=[p.pk]))
        self.assertEqual((p.brand.name, p.title, p.price, p.old_price, p.category.name), ("Saint Laurent", "Sneakers", 24990, 29990, "Обувь"))
        self.assertEqual(p.variants.get().size, "44 (29 см)")
        self.assertEqual(self.client.get(reverse("admin:shop_product_from_tg")).status_code, 200)
        self.assertContains(self.client.get(reverse("admin:shop_product_changelist")), "Добавить из Telegram")


class FavoritesAndPreorderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(name="Обувь", sketch="shoe")
        cls.stock = Product.objects.create(title="Sneakers", category=cls.cat, price=1000, condition="9")
        cls.sv = Variant.objects.create(product=cls.stock, size="42", stock=1)
        cls.pre = Product.objects.create(title="Tabi", category=cls.cat, price=24600, kind=Product.Kind.ORDER,
                                         origin=Product.Origin.KOREA)
        cls.pv = Variant.objects.create(product=cls.pre, size="40", stock=1)

    def test_sections_are_separate(self):
        self.assertEqual(list(self.client.get(reverse("shop:catalog")).context["products"]), [self.stock])
        r = self.client.get(reverse("shop:preorder"))
        self.assertEqual(list(r.context["products"]), [self.pre])
        self.assertContains(r, "без доставки")
        self.assertEqual(list(self.client.get(reverse("shop:preorder"), {"cat": "obuv"}).context["products"]), [self.pre])

    def test_card_labels(self):
        r = self.client.get(reverse("shop:catalog"))
        self.assertContains(r, "Состояние:")
        self.assertContains(r, "Размер:")
        self.assertEqual(self.pre.condition_label, "уточняйте")
        self.assertEqual(self.stock.condition_label, "9/10")

    def test_favorites_toggle(self):
        url = reverse("favorites:toggle")
        r = self.client.post(url, {"product": self.stock.pk}, HTTP_X_REQUESTED_WITH="fetch")
        self.assertEqual(r.json(), {"ok": True, "active": True, "count": 1})
        self.assertEqual(list(self.client.get(reverse("favorites:list")).context["products"]), [self.stock])
        r = self.client.post(url, {"product": self.stock.pk, "next": "https://evil.example/"})
        self.assertRedirects(r, "/", fetch_redirect_response=False)  # чужие адреса для возврата не принимаем
        self.assertEqual(self.client.get(reverse("favorites:list")).context["products"], [])

    def test_preorder_checkout_keeps_item(self):
        self.client.post(reverse("cart:add"), {"variant": self.pv.pk})
        self.client.post(reverse("cart:add"), {"variant": self.pv.pk})
        self.client.post(reverse("orders:checkout"), {
            "name": "Тест", "phone": "+7 900 123-45-67", "delivery": "cdek", "city": "Москва", "address": "ПВЗ", "agree": "on",
        })
        from apps.orders.models import Order
        self.assertEqual(Order.objects.get().total, 2 * 24600)
        self.pre.refresh_from_db(); self.pv.refresh_from_db()
        self.assertEqual((self.pre.status, self.pv.stock), (Product.Status.AVAILABLE, 1))

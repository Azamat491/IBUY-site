from django.core.paginator import Paginator
from django.db.models import Count, F, Max, Min, Prefetch, Q
from django.shortcuts import get_object_or_404, render

from .models import Brand, Category, Collection, Product, ProductImage

PER_PAGE = 24
SORTS = {
    "new": ("сначала новые", ("-created",)),
    "cheap": ("сначала дешевле", ("price", "-created")),
    "pricey": ("сначала дороже", ("-price", "-created")),
    "sale": ("сначала скидки", ("old_price", "-created")),
}


def with_cards(qs):
    """Всё, что нужно карточке товара, одним запросом."""
    return qs.select_related("brand", "category").prefetch_related(
        Prefetch("images", queryset=ProductImage.objects.order_by("sort_order", "id")), "variants"
    )


def catalog(request, category_slug=None, brand_slug=None):
    base = Product.objects.available()
    category = brand = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        base = base.filter(category=category)
    if brand_slug:
        brand = get_object_or_404(Brand, slug=brand_slug)
        base = base.filter(brand=brand)

    g = request.GET
    qs = base
    q = g.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(brand__name__icontains=q) | Q(description__icontains=q))
    sel_brands = g.getlist("brand")
    if sel_brands and not brand:
        qs = qs.filter(brand__slug__in=sel_brands)
    sel_sizes = g.getlist("size")
    if sel_sizes:
        qs = qs.filter(variants__size__in=sel_sizes, variants__stock__gt=0)
    if g.get("sale"):
        qs = qs.filter(old_price__isnull=False)
    if g.get("new"):
        qs = qs.filter(is_new=True)
    for key, lookup in (("min", "price__gte"), ("max", "price__lte")):
        if g.get(key, "").isdigit():
            qs = qs.filter(**{lookup: int(g[key])})

    sort = g.get("sort") if g.get("sort") in SORTS else "new"
    order = SORTS[sort][1]
    if sort == "sale":
        qs = qs.order_by(F("old_price").desc(nulls_last=True), "-created")
    else:
        qs = qs.order_by(*order)
    qs = with_cards(qs.distinct())

    page = Paginator(qs, PER_PAGE).get_page(g.get("page"))

    facets = {
        "categories": Category.objects.annotate(
            n=Count("products", filter=Q(products__in=Product.objects.available()))
        ).filter(n__gt=0).order_by("sort_order", "name"),
        "brands": Brand.objects.filter(products__in=base).annotate(n=Count("products", distinct=True)).order_by("name"),
        "sizes": sorted(
            set(base.filter(variants__stock__gt=0).values_list("variants__size", flat=True)),
            key=size_key,
        ),
        "price": base.aggregate(lo=Min("price"), hi=Max("price")),
    }
    params = g.copy()
    params.pop("page", None)

    return render(request, "shop/catalog.html", {
        "page": page,
        "products": page.object_list,
        "category": category,
        "brand": brand,
        "facets": facets,
        "sorts": [(k, v[0]) for k, v in SORTS.items()],
        "sort": sort,
        "q": q,
        "sel_brands": sel_brands,
        "sel_sizes": sel_sizes,
        "querystring": params.urlencode(),
        "has_filters": any(k in g for k in ("q", "brand", "size", "sale", "new", "min", "max")),
    })


SIZE_ORDER = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL"]


def size_key(s):
    head = (s or "").split(" ")[0].upper()
    if head in SIZE_ORDER:
        return (0, SIZE_ORDER.index(head), s)
    try:
        return (1, float(head.replace(",", ".")), s)
    except ValueError:
        return (2, 0, s)


def product_detail(request, slug):
    product = get_object_or_404(with_cards(Product.objects.published()), slug=slug)
    # Проданные вещи остаются доступны по ссылке (SEO, старые посты), но с пометкой.
    related = with_cards(
        Product.objects.available().exclude(pk=product.pk).filter(
            Q(category=product.category) | Q(brand=product.brand)
        )
    )[:8]
    return render(request, "shop/product.html", {"product": product, "related": related})


def brands(request):
    items = Brand.objects.annotate(
        n=Count("products", filter=Q(products__in=Product.objects.available()))
    ).filter(n__gt=0).order_by("name")
    groups = {}
    for b in items:
        letter = b.name[0].upper()
        letter = letter if letter.isalpha() else "#"
        groups.setdefault(letter, []).append(b)
    return render(request, "shop/brands.html", {"groups": sorted(groups.items())})


def collections(request):
    return render(request, "shop/collections.html", {
        "collections": Collection.objects.filter(is_active=True).annotate(n=Count("products"))
        .order_by("sort_order", "-year", "name"),
    })


def collection_detail(request, slug):
    collection = get_object_or_404(Collection, slug=slug, is_active=True)
    products = with_cards(collection.products.visible().order_by("created"))
    return render(request, "shop/collection.html", {"collection": collection, "products": products})

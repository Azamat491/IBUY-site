from decimal import Decimal
from urllib.parse import quote

from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def rub(value):
    """12990 → «12 990 ₽» (неразрывные пробелы)."""
    if value in (None, ""):
        return ""
    return f"{int(value):,}".replace(",", " ") + " ₽"


@register.filter
def plural(n, forms):
    """{{ n|plural:"вещь,вещи,вещей" }}"""
    one, few, many = forms.split(",")
    n = abs(int(n or 0))
    a, b = n % 10, n % 100
    if a == 1 and b != 11:
        return one
    if 2 <= a <= 4 and not 12 <= b <= 14:
        return few
    return many


@register.filter
def in_set(value, collection):
    return value in (collection or ())


@register.filter
def startswith(value, prefix):
    return bool(prefix) and str(value).startswith(str(prefix))


@register.simple_tag
def condition(product):
    """Шкала состояния 10 делений, как в брендбуке."""
    if product.is_new or product.condition is None:
        return product.condition_label
    c = Decimal(product.condition)
    ticks = []
    for i in range(1, 11):
        cls = "on" if i <= c else ("half" if i - Decimal("0.5") == c else "")
        ticks.append(f'<i class="{cls}"></i>')
    label = f"{c.normalize():f}".replace(".", ",")
    return mark_safe(f'<span class="ticks" aria-hidden="true" data-animate="ticks">{"".join(ticks)}</span>{label}/10')


@register.simple_tag(takes_context=True)
def qs_toggle(context, key, value):
    """Ссылка-фильтр: добавляет или убирает значение параметра, сбрасывая страницу."""
    params = context["request"].GET.copy()
    params.pop("page", None)
    values = params.getlist(key)
    value = str(value)
    if value in values:
        values.remove(value)
    else:
        values.append(value)
    params.setlist(key, values)
    return "?" + params.urlencode()


@register.simple_tag(takes_context=True)
def qs_set(context, key, value):
    params = context["request"].GET.copy()
    params.pop("page", None)
    if value in (None, ""):
        params.pop(key, None)
    else:
        params[key] = value
    return "?" + params.urlencode()


@register.simple_tag(takes_context=True)
def page_url(context, number):
    params = context["request"].GET.copy()
    params["page"] = number
    return "?" + params.urlencode()


@register.simple_tag
def tg_link(username, text=""):
    url = f"https://t.me/{username}"
    return f"{url}?text={quote(text)}" if text else url


@register.simple_tag
def tg_order_text(product, size=""):
    size = size or ", ".join(product.size_labels)
    return (
        f"Здравствуйте! Хочу заказать с сайта: {product.full_title}"
        + (f", размер {size}" if size else "")
        + f", {rub(product.price)}"
        + (f" (пост № {product.tg_post_id})" if product.tg_post_id else "")
        + "."
    )


# --- Технические эскизы (viewBox 0 0 240 172) --------------------------------
# Линии в духе технических чертежей из брендбука IBUY × =DDAPE.
SKETCH_PATHS = {
    "tee": ('<path d="M92 22 L64 30 L34 54 L48 76 L66 66 L66 132 L174 132 L174 66 L192 76 L206 54 L176 30 L148 22 Q120 42 92 22 Z"/>'
            '<path d="M98 25 Q120 47 142 25"/>', (66, 174)),
    "longsleeve": ('<path d="M92 20 L64 28 L44 60 L30 126 L46 130 L62 76 L66 134 L174 134 L178 76 L194 130 L210 126 L196 60 L176 28 L148 20 Q120 40 92 20 Z"/>'
                   '<path d="M98 23 Q120 45 142 23"/><path d="M32 118 L47 122 M193 122 L208 118"/>', (66, 174)),
    "hoodie": ('<path d="M90 30 L62 38 L44 72 L32 128 L48 131 L62 84 L66 138 L174 138 L178 84 L192 131 L208 128 L196 72 L178 38 L150 30"/>'
               '<path d="M90 30 Q84 6 120 4 Q156 6 150 30 Q140 46 120 46 Q100 46 90 30 Z"/>'
               '<path d="M110 46 L108 66 M130 46 L132 66"/><path d="M90 104 H150 L142 124 H98 Z"/><path d="M66 130 H174"/>', (66, 174)),
    "zip": ('<path d="M90 30 L62 38 L44 72 L32 128 L48 131 L62 84 L66 138 L174 138 L178 84 L192 131 L208 128 L196 72 L178 38 L150 30"/>'
            '<path d="M90 30 Q84 6 120 4 Q156 6 150 30 Q140 46 120 46 Q100 46 90 30 Z"/>'
            '<path d="M120 46 V138" stroke-dasharray="2 3"/><path d="M80 104 L96 124 M160 104 L144 124"/><path d="M66 130 H174"/>', (66, 174)),
    "jacket": ('<path d="M92 20 L62 30 L44 70 L36 128 L54 130 L64 82 L66 136 L174 136 L176 82 L186 130 L204 128 L196 70 L178 30 L148 20 Z"/>'
               '<path d="M92 20 L96 10 L144 10 L148 20"/><path d="M120 10 L120 136"/><path d="M66 127 L174 127"/>'
               '<path d="M38 120 L55 122 M185 122 L202 120"/><path d="M80 104 L92 90 M160 104 L148 90"/>', (66, 174)),
    "pants": ('<path d="M84 8 H156 L170 140 H130 L120 50 L110 140 H70 Z"/><path d="M84 18 H156"/>'
              '<path d="M92 18 Q96 34 112 34 M148 18 Q144 34 128 34"/><path d="M120 18 V50"/>', (70, 170)),
    "shoe": ('<path d="M34 120 H212 Q218 120 218 126 Q218 132 212 132 H34 Q28 132 28 126 Q28 120 34 120 Z"/>'
             '<path d="M38 120 L40 72 Q40 58 54 58 L84 60 Q92 74 110 76 L140 80 Q180 88 202 102 Q212 110 210 120"/>'
             '<path d="M104 79 L112 70 M118 81 L126 72 M132 83 L140 74"/><path d="M178 93 Q172 106 174 120"/>'
             '<path d="M40 72 Q32 62 44 56"/>', (28, 218)),
    "bag": ('<path d="M56 60 H184 L194 136 H46 Z"/><path d="M86 60 Q86 20 120 20 Q154 20 154 60"/>'
            '<path d="M56 78 H184"/><path d="M112 78 V92 H128 V78"/>', (46, 194)),
    "cap": ('<path d="M52 100 Q52 40 120 38 Q188 40 188 100 Z"/><path d="M52 100 Q120 92 188 100"/>'
            '<path d="M188 100 Q214 104 222 116 Q190 118 160 106"/><path d="M120 38 V100"/><circle cx="120" cy="36" r="3"/>', (52, 222)),
    "wallet": ('<rect x="40" y="36" width="160" height="100" rx="4"/><path d="M120 36 V136" stroke-dasharray="4 3"/>'
               '<path d="M50 50 H110 M50 62 H110 M130 50 H190 M130 62 H190"/>', (40, 200)),
    "belt": ('<path d="M16 76 H150 M16 96 H150"/><rect x="150" y="66" width="44" height="40" rx="4"/>'
             '<rect x="160" y="76" width="24" height="20" rx="2"/><path d="M194 76 H226 M194 96 H226"/>'
             '<circle cx="60" cy="86" r="2"/><circle cx="80" cy="86" r="2"/><circle cx="100" cy="86" r="2"/>', (16, 226)),
    "watch": ('<path d="M104 12 H136 L134 46 H106 Z"/><path d="M106 106 H134 L136 140 H104 Z"/><circle cx="120" cy="76" r="30"/>'
              '<circle cx="120" cy="76" r="24"/><path d="M150 72 H156 V80 H150"/><path d="M120 76 V60 M120 76 L131 82"/>', (104, 136)),
    "glasses": ('<path d="M30 70 H210"/><path d="M40 70 Q40 112 76 112 Q108 112 108 70"/><path d="M132 70 Q132 112 164 112 Q200 112 200 70"/>'
                '<path d="M108 74 Q120 66 132 74"/>', (30, 210)),
    "bracelet": ('<ellipse cx="112" cy="78" rx="64" ry="36"/><ellipse cx="112" cy="78" rx="56" ry="29" stroke-dasharray="3 4"/>'
                 '<path d="M176 78 L198 58 L191 78 L202 98 Z"/>', (48, 176)),
}


@register.simple_tag
def sketch(kind, label=""):
    paths, (a, b) = SKETCH_PATHS.get(kind, SKETCH_PATHS["tee"])
    mid = (a + b) / 2
    text = format_html('<text x="{}" y="167" text-anchor="middle">{}</text>', mid, label) if label else ""
    return mark_safe(
        '<svg class="sketch" viewBox="0 0 240 172" aria-hidden="true" focusable="false" data-animate="sketch">'
        f'<g class="sketch__draw">{paths}</g>'
        f'<g class="sketch__dim"><path d="M{a} 150 H{b}" stroke-dasharray="3 3"/><path d="M{a} 145 V155 M{b} 145 V155"/></g>'
        f"{text}</svg>"
    )


@register.simple_tag
def absolute(request, path):
    return request.build_absolute_uri(path)

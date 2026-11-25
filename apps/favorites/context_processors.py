from . import store


def favorites(request):
    fav = store.ids(request) if hasattr(request, "session") else []
    return {"fav_ids": set(fav), "fav_count": len(fav)}

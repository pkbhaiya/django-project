from django.conf import settings

def get_client_ip(request):
    """
    Conservatively get client IP.
    If behind a trusted proxy/CDN, configure it and then read X-Forwarded-For safely.
    """
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        # Use left-most IP (original client)
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")

def geo_lookup(ip: str):
    """
    Try GeoLite2 city database if configured.
    Returns (country, city). Fallback to ('', '').
    """
    db_path = getattr(settings, "GEOIP_CITY_DB", "") or ""
    if not db_path:
        return "", ""
    try:
        from geoip2.database import Reader
        reader = Reader(db_path)
        r = reader.city(ip)
        country = r.country.name or ""
        city = r.city.name or ""
        reader.close()
        return country or "", city or ""
    except Exception:
        return "", ""

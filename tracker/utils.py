def is_enhanced_request(request):
    """Return True if this request came from an HTMX (or equivalent) client.

    We check the standard HTMX header first (`HX-Request: true`) and fall
    back to the `X-Requested-With: XMLHttpRequest` header so a hand-rolled
    vanilla-JS fetch() client (see FAQ in the spec) is treated the same way.
    """
    if request.headers.get("HX-Request") == "true":
        return True
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return True
    return False

import json

from exlantix.auth import (
    code_from_redirect,
    parse_login_page,
    prettify_phone,
    s256_challenge,
    token_set_from_payload,
)


def test_prettify_phone_compact() -> None:
    assert prettify_phone("+79991234567") == "+7 (999) 123-45-67"
    assert prettify_phone("79991234567") == "+7 (999) 123-45-67"
    assert prettify_phone("89991234567") == "+7 (999) 123-45-67"
    assert prettify_phone("9991234567") == "+7 (999) 123-45-67"


def test_prettify_phone_already_formatted() -> None:
    assert prettify_phone("+7 (999) 123-45-67") == "+7 (999) 123-45-67"


def test_prettify_phone_unknown_format_untouched() -> None:
    assert prettify_phone("123") == "123"


def test_s256_known_vector() -> None:
    # RFC 7636, Appendix B.
    verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
    assert s256_challenge(verifier) == "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"


def test_code_from_fragment() -> None:
    location = "https://app.omoda.dev/auth#code=abc123&state=xyz&scope=openid"
    assert code_from_redirect(location, "https://app.omoda.dev/auth") == "abc123"


def test_code_from_query() -> None:
    location = "https://app.omoda.dev/auth?code=abc123&state=xyz"
    assert code_from_redirect(location, "https://app.omoda.dev/auth") == "abc123"


def test_code_from_foreign_redirect() -> None:
    assert code_from_redirect("https://evil.example/auth#code=abc", "https://app.omoda.dev/auth") is None


def test_parse_login_page() -> None:
    context = {
        "url": "/login",
        "state": {
            "loaderData": {
                "root": {"locale": "ru"},
                "routes/login/index": {
                    "isMobileApp": False,
                    "token": "CSRF-TOKEN",
                    "return": "http%3A%2F%2Fidp.prod.esteo.ru%2Flogin",
                },
            }
        },
    }
    html = (
        "<html><script>window.__remixContext = "
        + json.dumps(context)
        + ";</script></html>"
    )
    token, return_url = parse_login_page(html)
    assert token == "CSRF-TOKEN"
    assert return_url.startswith("http%3A%2F%2Fidp.prod.esteo.ru")


def test_token_set_from_payload() -> None:
    tokens = token_set_from_payload(
        {
            "access_token": "a",
            "refresh_token": "r",
            "expires_in": 3600,
            "token_type": "bearer",
        }
    )
    assert tokens.access_token == "a"
    assert tokens.refresh_token == "r"
    assert tokens.token_type == "bearer"
    assert tokens.expires_in > 3500

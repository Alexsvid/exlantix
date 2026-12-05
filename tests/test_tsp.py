from exlantix.tsp import even_secret, make_nonce, sign

SECRET = "RQUIP7rCoYd83Hd7792TbX498M4U094Ma9fA4D445A03a7665302"


def test_even_secret_uses_every_second_char() -> None:
    assert even_secret("abcdef") == "ace"
    assert even_secret(SECRET) == "RUProd3d72b48404af4450a650"


def test_make_nonce_is_18_digits() -> None:
    nonce = make_nonce()
    assert len(nonce) == 18
    assert nonce.isdigit()


def test_sign_known_vector() -> None:
    # Вектор зафиксирован по реализации tag 2 (с nonce).
    params = {"vin": "TESTVIN0000000001", "appId": "ru-1"}
    assert (
        sign(params, 1700000000000, "123456789012345678", secret=SECRET)
        == "05D49037A7407FFE996B0CDC198CCE5383FCB94D0EF05CF10DF78581387D42AB"
    )


def test_sign_tag1_without_nonce() -> None:
    # tagEncrypt=1 — как в приложении для РФ: nonce не участвует.
    params = {"vin": "TESTVIN0000000001", "appId": "ru-1"}
    assert (
        sign(params, 1700000000000, secret=SECRET)
        == "AA700E594A612AEFB4C1727385AB6A4BF7B4FB7C4E891DE319E7007EF67B0A7B"
    )


def test_sign_is_order_independent() -> None:
    first = sign({"b": "2", "a": "1"}, 1, secret=SECRET)
    second = sign({"a": "1", "b": "2"}, 1, secret=SECRET)
    assert first == second

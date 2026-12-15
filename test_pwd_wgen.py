"""Pruebas rápidas de la lógica de PWGEN (sin abrir la ventana)."""

import secrets
import string

try:  # nombre actual del módulo
    import PWGEN_DIC_1026 as m
except ImportError:  # nombre histórico
    import pwd_wgen as m

rng = secrets.SystemRandom()
words = m.load_words()
assert len(words) == 7776, len(words)
assert len(set(words)) == 7776, "hay palabras duplicadas"

# --- Contraseñas de caracteres -------------------------------------------
for _ in range(2000):
    pwd = m.build_password(
        20, rng, use_upper=True, use_digits=True, use_symbols=True,
        avoid_ambiguous=False,
    )
    assert len(pwd) == 20
    assert any(c in string.ascii_uppercase for c in pwd)
    assert any(c in string.digits for c in pwd)
    assert any(c in m.SYMBOLS for c in pwd)

for _ in range(500):
    pwd = m.build_password(
        12, rng, use_upper=False, use_digits=False, use_symbols=False,
        avoid_ambiguous=True,
    )
    assert len(pwd) == 12
    assert all(c in string.ascii_lowercase for c in pwd)
    assert not (set(pwd) & m.AMBIGUOUS)

# longitud mínima con todas las categorías
pwd = m.build_password(4, rng, use_upper=True, use_digits=True, use_symbols=True)
assert len(pwd) == 4

# --- Frases ---------------------------------------------------------------
for _ in range(500):
    # separador "|" porque la lista EFF ya contiene palabras con guion (p. ej. drop-down)
    phrase = m.build_passphrase(6, words, rng, separator="|")
    parts = phrase.split("|")
    assert len(parts) == 6, phrase
    assert all(p in words for p in parts)

phrase = m.build_passphrase(5, words, rng, separator=" ", capitalize=True, add_number=True)
parts = phrase.split(" ")
assert len(parts) == 6, phrase
assert parts[0][0].isupper()
assert parts[-1].isdigit() and len(parts[-1]) == 2

# --- Entropía -------------------------------------------------------------
b = m.entropy_bits(20, len(m._charset(True, True, True, False)))
assert 120 < b < 135, b
assert 76 < m.passphrase_entropy_bits(6) < 78
assert m.strength_rating(130) == "MUY FUERTE"
assert m.strength_rating(40) == "DÉBIL"

print("OK: todas las pruebas pasaron")
print("Ejemplo frase:", m.build_passphrase(6, words, rng))

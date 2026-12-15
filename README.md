# PWGEN DIC 10.26

A desktop password and passphrase (diceware) generator with a graphical interface. Single file, no installation, no internet connection.

- **CHARACTERS mode**: classic passwords with uppercase letters, digits and symbols, guaranteeing at least one character from every enabled category.
- **PASSPHRASE mode**: 3 to 10 words picked from the **EFF large wordlist** (7776 words, ~12.9 bits per word).

All randomness comes from `secrets.SystemRandom()`, the operating system's cryptographic generator: no `random`, no modulo bias.

---

## Entropy: how many words do you need

Every word in the EFF list contributes `log₂(7776) ≈ 12.9` bits.

| Words | Entropy | Recommended use |
| ----- | ------- | --------------- |
| 5 | ~65 bits | Acceptable, but tight for a master key |
| **6** | **~77 bits** | **EFF recommended minimum** |
| **7** | **~90 bits** | **Recommended for a password manager** |
| 8 | ~103 bits | Comfortable margin |
| 10 | ~129 bits | Overkill |

Capitalizing or appending a number adds very few bits (~1–3). Going from 6 to 7 words adds 13. If in doubt, add a word, not decorations.

> Accented characters and dead keys add no security and do break the password on other keyboards. The bundled list is plain ASCII on purpose.

---

## Requirements

- Python 3.10 or newer
- [`customtkinter`](https://github.com/TomSchimansky/CustomTkinter)

```bash
pip install customtkinter
```

## Run

```bash
python PWGEN_DIC_1026.py
```

`eff_large_words.txt` must be **in the same folder** as the `.py`. If it is missing, PASSPHRASE mode shows an in-window warning instead of crashing.

## Shortcuts

| Key | Action |
| --- | ------ |
| `Ctrl+G` | Generate again |
| `Ctrl+C` | Copy to clipboard |

The clipboard clears itself after 30 seconds, and only if its content has not changed in the meantime.

## Build a `.exe`

The `.spec` bundles the wordlist inside the executable, so the resulting `.exe` is self-contained:

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean PWGEN_DIC_1026.spec
```

The output lands in `dist/PWGEN_DIC_1026.exe` (~20 MB, Windows x64).

Because the executable is unsigned, Windows SmartScreen will warn the first time: *More info → Run anyway*.

## Tests

```bash
python test_pwd_wgen.py
```

It checks 2000 passwords and 500 passphrases: length, character-category coverage, ambiguous-character exclusion and separator handling.

---

## Security

- Local and offline generation. No network, no telemetry, no storage of anything.
- The clipboard is a real weak point: on a machine with a keylogger or a shared clipboard, the password can be captured before the app clears it.
- For a master key: generate it here, write it down on paper and store it somewhere other than the digital backup.

## Credits

Wordlist: [EFF Large Wordlist for Passphrases](https://www.eff.org/dice) (Electronic Frontier Foundation, 2016), released under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The `eff_large_words.txt` filename is kept for compatibility; the file is distributed unmodified.

Inspired by Diceware, by Arnold G. Reinhold.

## License

MIT — see [LICENSE](LICENSE).

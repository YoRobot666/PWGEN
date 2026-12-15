"""PWGEN DIC 10.26 — generador de contraseñas y frases (diceware).

Modos:
  - CARACTERES: mayúsculas / dígitos / símbolos, longitud configurable.
  - FRASE: palabras aleatorias de la lista EFF (7776 palabras).

Aleatoriedad: secrets.SystemRandom (CSPRNG del sistema, sin sesgo).
"""

from __future__ import annotations

import math
import secrets
import string
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path

import customtkinter as ctk

# --------------------------------------------------------------------------
# Configuración
# --------------------------------------------------------------------------

EFF_FILE = Path(__file__).with_name("eff_large_words.txt")
EFF_WORDS_TOTAL = 7776  # 6^5 -> 12.925 bits por palabra
SYMBOLS = "!@#$%_-.+="
AMBIGUOUS = set("Il1O0o")
CLEAR_CLIPBOARD_MS = 30_000

ctk.set_appearance_mode("dark")


# --------------------------------------------------------------------------
# Lógica pura (testeable sin GUI)
# --------------------------------------------------------------------------


def load_words(path: Path = EFF_FILE) -> list[str]:
    """Carga la lista de palabras, una por línea."""
    words = [w.strip() for w in path.read_text(encoding="utf-8").splitlines()]
    words = [w for w in words if w]
    if len(words) < 1024:
        raise ValueError(f"Lista de palabras sospechosamente corta: {len(words)}")
    return words


def _charset(use_upper: bool, use_digits: bool, use_symbols: bool, avoid_ambiguous: bool) -> str:
    chars = string.ascii_lowercase
    if use_upper:
        chars += string.ascii_uppercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += SYMBOLS
    if avoid_ambiguous:
        chars = "".join(c for c in chars if c not in AMBIGUOUS)
    return chars


def build_password(
    length: int,
    rng: secrets.SystemRandom,
    use_upper: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    avoid_ambiguous: bool = False,
) -> str:
    """Contraseña aleatoria garantizando al menos un carácter de cada clase elegida."""
    chars = _charset(use_upper, use_digits, use_symbols, avoid_ambiguous)
    pools = [string.ascii_lowercase]
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols:
        pools.append(SYMBOLS)

    if avoid_ambiguous:
        pools = ["".join(c for c in p if c not in AMBIGUOUS) for p in pools]

    required = [rng.choice(pool) for pool in pools]
    if length < len(required):
        raise ValueError("La longitud no alcanza para las categorías seleccionadas")

    result = required + [rng.choice(chars) for _ in range(length - len(required))]
    rng.shuffle(result)
    return "".join(result)


def build_passphrase(
    word_count: int,
    words: list[str],
    rng: secrets.SystemRandom,
    separator: str = "-",
    capitalize: bool = False,
    add_number: bool = False,
) -> str:
    """Frase diceware: palabras elegidas con reemplazo y reparto uniforme."""
    if word_count < 1:
        raise ValueError("La frase necesita al menos una palabra")
    picked = [rng.choice(words) for _ in range(word_count)]
    if capitalize:
        picked = [w.capitalize() for w in picked]
    phrase = separator.join(picked)
    if add_number:
        phrase += separator + "".join(str(rng.randrange(10)) for _ in range(2))
    return phrase


def entropy_bits(length: int, charset_size: int) -> float:
    if charset_size <= 1 or length <= 0:
        return 0.0
    return length * math.log2(charset_size)


def passphrase_entropy_bits(word_count: int) -> float:
    return word_count * math.log2(EFF_WORDS_TOTAL)


def strength_rating(bits: float) -> str:
    if bits < 50:
        return "DÉBIL"
    if bits < 70:
        return "ACEPTABLE"
    if bits < 90:
        return "FUERTE"
    return "MUY FUERTE"


# --------------------------------------------------------------------------
# Interfaz
# --------------------------------------------------------------------------


class App(ctk.CTk):
    # Paleta
    ELECTRIC = "#00E5FF"
    ELECTRIC_HOVER = "#00B8CC"
    DIM = "#8A8A93"
    BG = "#0A0A0B"
    PANEL = "#141416"

    def __init__(self) -> None:
        super().__init__()
        self.title("PWGEN DIC 10.26")
        self.geometry("640x360")  # 16:9
        self.resizable(False, False)
        self.configure(fg_color=self.BG)

        self.rng = secrets.SystemRandom()
        self.words: list[str] = []
        self.current_pwd = ""
        self.show_plain = False
        self.mode_name = "CARACTERES"
        self._clear_job: str | None = None

        self._build_ui()
        self._try_load_words()
        self._set_mode("CARACTERES")  # deja visible el panel inicial

    # ---------------------------------------------------------------- UI --

    def _build_ui(self) -> None:
        main = ctk.CTkFrame(
            self, fg_color=self.PANEL, corner_radius=12,
            border_width=1, border_color="#1E1E20",
        )
        main.pack(padx=12, pady=12, fill="both", expand=True)

        header = ctk.CTkFrame(main, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(8, 2))
        ctk.CTkLabel(
            header, text="PWGEN", font=("Segoe UI", 16, "bold"),
            text_color="#FFFFFF",
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="DIC 10.26", font=("Consolas", 10),
            text_color=self.ELECTRIC,
        ).pack(side="left", padx=(10, 0))

        # Resultado
        box = ctk.CTkFrame(
            main, fg_color=self.BG, corner_radius=9,
            border_width=1, border_color="#252529",
        )
        box.pack(fill="x", padx=14, pady=4)
        self.pwd_var = tk.StringVar(value="")
        self.pwd_label = ctk.CTkLabel(
            box, textvariable=self.pwd_var, font=("Consolas", 15),
            text_color="#FFFFFF", anchor="w",
        )
        self.pwd_label.pack(side="left", padx=12, pady=8, fill="x", expand=True)

        self.eye_btn = ctk.CTkButton(
            box, text="👁", width=32, height=26, corner_radius=6,
            fg_color=self.BG, border_width=1, border_color="#2A2A2E",
            text_color=self.DIM, hover_color="#1A1A1E",
            command=self.toggle_visible,
        )
        self.eye_btn.pack(side="right", padx=(0, 4), pady=6)

        self.copy_btn = ctk.CTkButton(
            box, text="COPIAR", command=self.copiar, width=74, height=26,
            corner_radius=6, font=("Segoe UI", 10, "bold"),
            fg_color=self.BG, border_width=1, border_color=self.ELECTRIC,
            text_color=self.ELECTRIC, hover_color="#1A1A1E",
        )
        self.copy_btn.pack(side="right", padx=6, pady=6)

        # Entropía
        self.entropy_label = ctk.CTkLabel(
            main, text="", font=("Consolas", 9), text_color=self.DIM,
        )
        self.entropy_label.pack(anchor="w", padx=18, pady=(0, 4))

        # Selector de modo (botones propios: control total del color del texto)
        mode_row = ctk.CTkFrame(main, fg_color="transparent")
        mode_row.pack(fill="x", padx=14, pady=(0, 6))

        self.btn_chars = ctk.CTkButton(
            mode_row, text="CARACTERES", width=112, height=26,
            corner_radius=6, font=("Segoe UI", 10, "bold"),
            command=lambda: self._set_mode("CARACTERES"),
        )
        self.btn_chars.pack(side="left", padx=(0, 6))
        self.btn_phrase = ctk.CTkButton(
            mode_row, text="FRASE", width=112, height=26,
            corner_radius=6, font=("Segoe UI", 10, "bold"),
            command=lambda: self._set_mode("FRASE"),
        )
        self.btn_phrase.pack(side="left")

        # Contenedor de paneles
        self.panels = ctk.CTkFrame(main, fg_color="transparent")
        self.panels.pack(fill="both", expand=True, padx=14)

        self._build_chars_panel(self.panels)
        self._build_phrase_panel(self.panels)

        # Botón principal
        btn_wrap = ctk.CTkFrame(main, fg_color="transparent")
        btn_wrap.pack(fill="x", padx=14, pady=(2, 8))
        self.gen_btn = ctk.CTkButton(
            btn_wrap, text="GENERAR NUEVA CONTRASEÑA",
            command=self.generar, width=400, height=34, corner_radius=8,
            font=("Segoe UI", 11, "bold"), fg_color=self.ELECTRIC,
            text_color="#000000", hover_color=self.ELECTRIC_HOVER,
        )
        self.gen_btn.pack(anchor="center")

        self.bind("<Control-g>", lambda _e: self.generar())
        self.bind("<Control-G>", lambda _e: self.generar())

    def _build_chars_panel(self, parent: ctk.CTkFrame) -> None:
        self.chars_panel = ctk.CTkFrame(parent, fg_color="transparent")

        ctk.CTkLabel(
            self.chars_panel, text="LONGITUD", font=("Segoe UI", 9, "bold"),
            text_color=self.DIM,
        ).pack(anchor="w")
        self.length_var = tk.IntVar(value=20)
        ctk.CTkSlider(
            self.chars_panel, from_=8, to=64, number_of_steps=56,
            command=self.update_length, fg_color="#252529",
            progress_color=self.ELECTRIC, button_color="#FFFFFF",
            button_hover_color=self.ELECTRIC, height=14,
        ).pack(fill="x", pady=(2, 0))
        self.length_label = ctk.CTkLabel(
            self.chars_panel, text="20 caracteres", font=("Segoe UI", 10),
            text_color="#FFFFFF",
        )
        self.length_label.pack(anchor="w")

        ctk.CTkLabel(
            self.chars_panel, text="INCLUIR", font=("Segoe UI", 9, "bold"),
            text_color=self.DIM,
        ).pack(anchor="w", pady=(6, 0))

        checks = ctk.CTkFrame(self.chars_panel, fg_color="transparent")
        checks.pack(fill="x", pady=(2, 0))

        self.upper_var = tk.BooleanVar(value=True)
        self.num_var = tk.BooleanVar(value=True)
        self.sym_var = tk.BooleanVar(value=True)
        self.no_amb_var = tk.BooleanVar(value=False)

        for text, var in (
            ("A-Z", self.upper_var),
            ("0-9", self.num_var),
            ("!@#", self.sym_var),
            ("sin ambiguos (Il1O0o)", self.no_amb_var),
        ):
            ctk.CTkCheckBox(
                checks, text=text, variable=var, font=("Segoe UI", 11),
                text_color="#D1D1D6", fg_color=self.ELECTRIC,
                border_color="#2A2A2E", checkmark_color="#000000",
                corner_radius=3, checkbox_width=16, checkbox_height=16,
            ).pack(side="left", padx=(0, 14))

    def _build_phrase_panel(self, parent: ctk.CTkFrame) -> None:
        self.phrase_panel = ctk.CTkFrame(parent, fg_color="transparent")

        ctk.CTkLabel(
            self.phrase_panel, text="PALABRAS", font=("Segoe UI", 9, "bold"),
            text_color=self.DIM,
        ).pack(anchor="w")
        self.words_var = tk.IntVar(value=6)
        ctk.CTkSlider(
            self.phrase_panel, from_=3, to=10, number_of_steps=7,
            command=self.update_words, fg_color="#252529",
            progress_color=self.ELECTRIC, button_color="#FFFFFF",
            button_hover_color=self.ELECTRIC, height=14,
        ).pack(fill="x", pady=(2, 0))
        self.words_label = ctk.CTkLabel(
            self.phrase_panel, text="6 palabras", font=("Segoe UI", 10),
            text_color="#FFFFFF",
        )
        self.words_label.pack(anchor="w")

        opts = ctk.CTkFrame(self.phrase_panel, fg_color="transparent")
        opts.pack(fill="x", pady=(4, 0))

        ctk.CTkLabel(
            opts, text="SEPARADOR", font=("Segoe UI", 9, "bold"),
            text_color=self.DIM,
        ).pack(side="left", padx=(0, 6))
        self.sep_var = tk.StringVar(value="-")
        ctk.CTkEntry(
            opts, textvariable=self.sep_var, width=40, height=24,
            fg_color=self.BG, border_color="#2A2A2E",
            font=("Consolas", 12), justify="center",
        ).pack(side="left", padx=(0, 14))

        self.cap_var = tk.BooleanVar(value=False)
        self.addnum_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            opts, text="Capitalizar", variable=self.cap_var,
            font=("Segoe UI", 11), text_color="#D1D1D6",
            fg_color=self.ELECTRIC, border_color="#2A2A2E",
            checkmark_color="#000000", corner_radius=3,
            checkbox_width=16, checkbox_height=16,
        ).pack(side="left", padx=(0, 14))
        ctk.CTkCheckBox(
            opts, text="Añadir número", variable=self.addnum_var,
            font=("Segoe UI", 11), text_color="#D1D1D6",
            fg_color=self.ELECTRIC, border_color="#2A2A2E",
            checkmark_color="#000000", corner_radius=3,
            checkbox_width=16, checkbox_height=16,
        ).pack(side="left")

        self.hint_label = ctk.CTkLabel(
            self.phrase_panel,
            text="Fuente: lista EFF de 7776 palabras",
            font=("Consolas", 9), text_color="#4A4A52",
        )
        self.hint_label.pack(anchor="w", pady=(2, 0))

    # ------------------------------------------------------------ Lógica --

    def _try_load_words(self) -> None:
        try:
            self.words = load_words()
        except Exception as exc:  # lista ausente o corrupta
            self.words = []
            self.hint_label.configure(
                text=f"No se pudo cargar {EFF_FILE.name}: {exc}",
                text_color="#FF5555",
            )

    def _style_mode_buttons(self) -> None:
        """Seleccionado: fondo eléctrico + texto NEGRO. Inactivo: texto gris claro."""
        for name, btn in (("CARACTERES", self.btn_chars), ("FRASE", self.btn_phrase)):
            if name == self.mode_name:
                btn.configure(
                    fg_color=self.ELECTRIC, text_color="#000000",
                    hover_color=self.ELECTRIC_HOVER, border_width=0,
                )
            else:
                btn.configure(
                    fg_color="#1A1A1E", text_color="#D1D1D6",
                    hover_color="#252529", border_width=0,
                )

    def _set_mode(self, name: str) -> None:
        self.mode_name = name
        self._style_mode_buttons()
        if name == "FRASE":
            self.chars_panel.pack_forget()
            self.phrase_panel.pack(fill="both", expand=True)
            self.gen_btn.configure(text="GENERAR NUEVA FRASE")
        else:
            self.phrase_panel.pack_forget()
            self.chars_panel.pack(fill="both", expand=True)
            self.gen_btn.configure(text="GENERAR NUEVA CONTRASEÑA")
        self.generar()

    def update_length(self, val: float) -> None:
        v = int(val)
        self.length_var.set(v)
        self.length_label.configure(text=f"{v} caracteres")

    def update_words(self, val: float) -> None:
        v = int(val)
        self.words_var.set(v)
        self.words_label.configure(text=f"{v} palabras")

    def generar(self) -> None:
        try:
            if self.mode_name == "FRASE":
                self.current_pwd = build_passphrase(
                    self.words_var.get(), self.words,
                    self.rng,
                    separator=self.sep_var.get() or "-",
                    capitalize=self.cap_var.get(),
                    add_number=self.addnum_var.get(),
                )
                bits = passphrase_entropy_bits(self.words_var.get())
            else:
                self.current_pwd = build_password(
                    self.length_var.get(), self.rng,
                    use_upper=self.upper_var.get(),
                    use_digits=self.num_var.get(),
                    use_symbols=self.sym_var.get(),
                    avoid_ambiguous=self.no_amb_var.get(),
                )
                size = len(_charset(
                    self.upper_var.get(), self.num_var.get(),
                    self.sym_var.get(), self.no_amb_var.get(),
                ))
                bits = entropy_bits(self.length_var.get(), size)
        except Exception as exc:
            self.pwd_var.set(f"Error: {exc}")
            self.entropy_label.configure(text="")
            return

        self._render()
        self.entropy_label.configure(
            text=f"≈ {bits:.0f} bits · {strength_rating(bits)}",
            text_color=self.ELECTRIC if bits >= 70 else "#FFAA00",
        )

    def _fit_size(self, text: str) -> int:
        """Mayor tamaño (<=18) que cabe en el ancho disponible del recuadro."""
        try:
            width = self.pwd_label.master.winfo_width()
        except Exception:
            width = 0
        if width <= 1:  # aún sin layout: ancho típico del recuadro
            width = 560
        avail = max(150, width - 128)  # deja sitio a COPIAR + 👁
        for size in range(18, 10, -1):
            if tkfont.Font(family="Consolas", size=size).measure(text) <= avail:
                return size
        return 11

    def _render(self) -> None:
        n = len(self.current_pwd)
        shown = self.current_pwd if self.show_plain else "•" * n
        if self.mode_name == "FRASE":
            # frases = texto más grande, ajustado al ancho real del recuadro
            size = self._fit_size(shown)
        else:
            size = 15 if n <= 32 else (13 if n <= 44 else 11)
        self.pwd_label.configure(font=("Consolas", size))
        self.pwd_var.set(shown)

    def toggle_visible(self) -> None:
        self.show_plain = not self.show_plain
        self.eye_btn.configure(text_color=self.ELECTRIC if self.show_plain else self.DIM)
        self._render()

    def copiar(self) -> None:
        if not self.current_pwd:
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_pwd)
        self.copy_btn.configure(
            text="¡COPIADO!", fg_color=self.ELECTRIC, text_color="#000000",
        )
        self.after(1200, self._reset_copy_btn)
        if self._clear_job is not None:
            self.after_cancel(self._clear_job)
        self._clear_job = self.after(CLEAR_CLIPBOARD_MS, self._clear_clipboard)

    def _reset_copy_btn(self) -> None:
        self.copy_btn.configure(
            text="COPIAR", fg_color=self.BG, text_color=self.ELECTRIC,
        )

    def _clear_clipboard(self) -> None:
        try:
            if self.clipboard_get() == self.current_pwd:
                self.clipboard_clear()
                self.clipboard_append("")
        except tk.TclError:
            pass
        self._clear_job = None


if __name__ == "__main__":
    App().mainloop()

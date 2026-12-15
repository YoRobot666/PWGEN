# PWGEN DIC 10.26

Generador de contraseñas y frases (diceware) para escritorio, con interfaz gráfica en español. Un solo archivo, sin instalación y sin conexión a internet.

- **Modo CARACTERES**: contraseñas clásicas con mayúsculas, dígitos y símbolos, garantizando al menos un carácter de cada categoría activa.
- **Modo FRASE**: frases de 3 a 10 palabras elegidas de la lista **EFF large wordlist** (7776 palabras, ~12.9 bits por palabra).

Todo el azar sale de `secrets.SystemRandom()`, el generador criptográfico del sistema operativo: sin `random`, sin sesgo por módulo.

---

## Entropía: cuántas palabras necesitas

Cada palabra de la lista EFF aporta `log₂(7776) ≈ 12.9` bits.

| Palabras | Entropía | Uso recomendado |
| -------- | -------- | --------------- |
| 5 | ~65 bits | Aceptable, pero justo para una llave maestra |
| **6** | **~77 bits** | **Mínimo recomendado por la EFF** |
| **7** | **~90 bits** | **Recomendado para un gestor de contraseñas** |
| 8 | ~103 bits | Margen amplio |
| 10 | ~129 bits | Excesivo |

Capitalizar o añadir un número aporta muy pocos bits (~1–3). Subir de 6 a 7 palabras aporta 13. Si dudas, añade una palabra, no adornos.

> Los acentos y las teclas muertas no aportan seguridad y sí rompen la contraseña en teclados distintos. La lista incluida es ASCII puro a propósito.

---

## Requisitos

- Python 3.10 o superior
- [`customtkinter`](https://github.com/TomSchimansky/CustomTkinter)

```bash
pip install customtkinter
```

## Ejecutar

```bash
python PWGEN_DIC_1026.py
```

`eff_large_words.txt` debe estar **en la misma carpeta** que el `.py`. Si falta, el modo FRASE muestra un aviso dentro de la ventana en lugar de romperse.

## Atajos

| Tecla | Acción |
| ----- | ------ |
| `Ctrl+G` | Generar de nuevo |
| `Ctrl+C` | Copiar al portapapeles |

El portapapeles se limpia solo a los 30 segundos, y únicamente si el contenido no cambió mientras tanto.

## Compilar a `.exe`

El `.spec` ya empaqueta la lista de palabras dentro del ejecutable, así que el `.exe` resultante es autónomo:

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean PWGEN_DIC_1026.spec
```

El resultado queda en `dist/PWGEN_DIC_1026.exe` (~20 MB, Windows x64).

Como el ejecutable no está firmado, la primera vez Windows SmartScreen mostrará un aviso: *Más información → Ejecutar de todas formas*.

## Pruebas

```bash
python test_pwd_wgen.py
```

Comprueba 2000 contraseñas y 500 frases: longitud, cobertura de categorías, exclusión de caracteres ambiguos y separadores.

---

## Seguridad

- Generación local y offline. No hay red, ni telemetría, ni almacenamiento de nada.
- El portapapeles es un punto débil real: en un equipo con keylogger o portapapeles compartido, la contraseña puede capturarse antes de que la app lo limpie.
- Para una llave maestra: genérala aquí, escríbela en papel y guárdala en un lugar distinto al del respaldo digital.

## Créditos

Lista de palabras: [EFF Large Wordlist for Passphrases](https://www.eff.org/dice) (Electronic Frontier Foundation, 2016), publicada bajo [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). El nombre `eff_large_words.txt` se conserva por compatibilidad; el archivo se distribuye sin modificaciones.

Inspirado en Diceware, de Arnold G. Reinhold.

## Licencia

MIT — ver [LICENSE](LICENSE).

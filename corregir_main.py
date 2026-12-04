# -*- coding: utf-8 -*-
"""Parchea main.py: evita NoneType al extraer CSRF en /up y /rmc.

Uso:
    python corregir_main.py main.py

Crea main.py.bak antes de modificar el archivo. No cambia otras funciones.
"""
import re
import shutil
import sys
from pathlib import Path


def replace_csrf_unsafe(source: str, variable: str) -> tuple[str, int]:
    # Reemplaza las variantes de una línea o varias líneas que usan
    # find(... )['value'] sin comprobar si find devolvió None.
    pattern = re.compile(
        r"(?P<indent>^[ \t]*)" + re.escape(variable) +
        r"\s*=\s*BeautifulSoup\((?P<text>[^\n]+),\s*['\"]html\.parser['\"]\)"
        r"\.find\(['\"]input['\"],\s*\{['\"]name['\"]:\s*['\"]csrfToken['\"]\}\)"
        r"\[['\"]value['\"]\]",
        re.MULTILINE,
    )

    replacement = (
        r"\g<indent>csrf_input = BeautifulSoup(\g<text>, 'html.parser').find("
        r"'input', {'name': 'csrfToken'})\n"
        r"\g<indent>" + variable +
        r" = csrf_input.get('value', '') if csrf_input else ''\n"
        r"\g<indent>if not " + variable + r":\n"
        r"\g<indent>    csrf_match = re.search("
        r"r'''csrfToken[\"']?\s*:\s*[\"']([^\"']+)''', " +
        r"\g<text> + ")\n"
        r"\g<indent>    " + variable +
        r" = csrf_match.group(1) if csrf_match else ''\n"
        r"\g<indent>if not " + variable + r":\n"
        r"\g<indent>    raise RuntimeError('No se encontró csrfToken en la página OJS')"
    )
    return pattern.subn(replacement, source)


def main() -> int:
    if len(sys.argv) != 2:
        print('Uso: python corregir_main.py ruta/a/main.py')
        return 2

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f'No existe el archivo: {path}')
        return 2

    source = path.read_text(encoding='utf-8')
    original = source
    source, n_up = replace_csrf_unsafe(source, 'token_login')
    source, n_rmc = replace_csrf_unsafe(source, 'token_csrf')

    if 'import re' not in source:
        source = 'import re\n' + source

    # No inventa un API ID. Asegura que el usuario configure un entero válido.
    if re.search(r'^\s*api_id\s*=\s*$', source, re.MULTILINE):
        print('ERROR: api_id está vacío. Completa api_id con tu ID numérico antes de iniciar el bot.')
        return 1

    if source == original:
        print('No se encontraron las expresiones inseguras esperadas; no se modificó el archivo.')
        print('Busca manualmente los accesos a .find(...)[\'value\'] en /up y /rmc.')
        return 1

    backup = path.with_suffix(path.suffix + '.bak')
    shutil.copy2(path, backup)
    path.write_text(source, encoding='utf-8')

    print(f'Archivo corregido: {path}')
    print(f'Respaldo original: {backup}')
    print(f'Cambios: token_login={n_up}, token_csrf={n_rmc}')
    print('Revisa que api_id, api_hash y bot_token estén configurados antes de arrancar.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

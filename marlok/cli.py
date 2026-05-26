import argparse
import os
import subprocess
import sys
from .core import create_app


def resolve_project_dir(name):
    """Encuentra el directorio del proyecto independientemente de desde dónde se llame."""
    cwd = os.getcwd()
    if os.path.isdir(os.path.join(cwd, name)) and os.path.basename(cwd) != name:
        return os.path.join(cwd, name)
    elif os.path.basename(cwd) == name:
        return cwd
    elif os.path.isdir(os.path.join(cwd, "..", name)):
        return os.path.abspath(os.path.join(cwd, "..", name))
    else:
        print(f"Error: no se encontró el proyecto '{name}'", file=sys.stderr)
        sys.exit(1)


def run_marlok_cmd(name, cmd):
    project_dir = resolve_project_dir(name)
    marlok_script = os.path.join(project_dir, "marlok.py")
    if not os.path.exists(marlok_script):
        print(f"Error: no se encontró marlok.py en '{project_dir}'", file=sys.stderr)
        sys.exit(1)
    result = subprocess.run([sys.executable, "marlok.py", cmd], cwd=project_dir)
    sys.exit(result.returncode)


def build_app(name):
    """Compila el proyecto Python + core.pyd en ejecutable nativo."""
    project_dir = resolve_project_dir(name)

    # Verificar que existe el binario nativo
    core_path = os.path.join(project_dir, "app", "core.pyd")
    if not os.path.exists(core_path):
        print(f"Error: no se encontró app/core.pyd en '{project_dir}'", file=sys.stderr)
        print("Ejecuta 'marlok create-app' primero para generar el binario.", file=sys.stderr)
        sys.exit(1)

    # Verificar PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller no está instalado. Instálalo con: pip install pyinstaller", file=sys.stderr)
        sys.exit(1)

    # Entry point del proyecto (run.py para build, no marlok.py)
    entry = os.path.join(project_dir, "run.py")
    if not os.path.exists(entry):
        entry = os.path.join(project_dir, "marlok.py")
    if not os.path.exists(entry):
        print(f"Error: no se encontró run.py ni marlok.py en '{project_dir}'", file=sys.stderr)
        sys.exit(1)

    # Directorio de salida
    dist_dir = os.path.join(project_dir, "dist")
    build_dir = os.path.join(project_dir, "build")

    print(f"Compilando '{name}' en ejecutable nativo para {sys.platform}...")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", name,
        "--onefile",
        "--windowed",
        "--noconfirm",
        "--distpath", dist_dir,
        "--workpath", build_dir,
        "--add-data", f"app{os.pathsep}app",
        "--add-data", f"src{os.pathsep}src",
        "--add-data", f"assets{os.pathsep}assets",
        "--hidden-import", "app",
        "--hidden-import", "app.core",
        "--hidden-import", "src",
        "--hidden-import", "src.views.login",
        "--hidden-import", "src.config.login",
    ]

    # Icono personalizado
    icon_path = os.path.join(project_dir, "icon.ico")
    if os.path.exists(icon_path):
        cmd.append(f"--icon={icon_path}")

    cmd.append(entry)

    result = subprocess.run(cmd, cwd=project_dir)
    if result.returncode != 0:
        print("Error durante la compilación.", file=sys.stderr)
        sys.exit(1)

    exe_name = f"{name}.exe" if sys.platform == "win32" else name
    exe_path = os.path.join(dist_dir, exe_name)
    if not os.path.exists(exe_path):
        exe_path = os.path.join(dist_dir, name, exe_name)

    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"\n[OK] Aplicacion compilada exitosamente!")
        print(f"   [{exe_path}] ({size_mb:.1f} MB)")
        print(f"   Ejecuta: {exe_path}")
    else:
        print(f"[!] Build completado pero no se encontro el ejecutable en {dist_dir}")


def main():
    parser = argparse.ArgumentParser(prog="marlok")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # create-app
    create_parser = subparsers.add_parser("create-app", help="Crear nueva aplicación")
    create_parser.add_argument("name", help="Nombre del proyecto")
    create_parser.add_argument("--path", help="Directorio destino", default=".")
    create_parser.add_argument("--title-padding-left",     type=float, help="Padding izquierdo del título (px lógicos)")
    create_parser.add_argument("--title-padding-right",    type=float, help="Padding derecho del título (px lógicos)")
    create_parser.add_argument("--title-position-top",     type=float, help="Posición vertical del título desde arriba (px lógicos)")
    create_parser.add_argument("--subtitle-padding-left",  type=float, help="Padding izquierdo del subtítulo (px lógicos)")
    create_parser.add_argument("--subtitle-padding-right", type=float, help="Padding derecho del subtítulo (px lógicos)")
    create_parser.add_argument("--subtitle-position-top",  type=float, help="Posición vertical del subtítulo desde arriba (px lógicos)")
    create_parser.add_argument("--title-font-size",        type=float, help="Tamaño de fuente del título (pt)")
    create_parser.add_argument("--subtitle-font-size",     type=float, help="Tamaño de fuente del subtítulo (pt)")
    create_parser.add_argument("--title-color",            help="Color del título ('#RRGGBB')")
    create_parser.add_argument("--title-weight",           type=int,   help="Peso de fuente del título (ej: 400, 500, 700)")
    create_parser.add_argument("--subtitle-color",         help="Color del subtítulo ('#RRGGBB')")
    create_parser.add_argument("--subtitle-weight",        type=int,   help="Peso de fuente del subtítulo (ej: 400, 500, 700)")
    create_parser.add_argument("--logo-size",              type=float, help="Tamaño del logo principal en px lógicos")
    create_parser.add_argument("--logo-top",               type=float, help="Posición vertical del logo principal desde arriba (px lógicos)")
    create_parser.add_argument("--logo-path",              help="Ruta al SVG del logo principal (relativa a assets/)")
    create_parser.add_argument("--secondary-logo-size",    type=float, help="Tamaño del logo secundario en px lógicos")
    create_parser.add_argument("--secondary-logo-top",     type=float, help="Posición vertical del logo secundario desde arriba (px lógicos)")
    create_parser.add_argument("--secondary-logo-path",    help="Ruta al SVG del logo secundario (relativa a assets/)")
    create_parser.add_argument("--user-icon-path",         help="Ruta al SVG del icono de usuario (relativa a assets/)")
    create_parser.add_argument("--lock-icon-path",         help="Ruta al SVG del icono de candado (relativa a assets/)")
    create_parser.add_argument("--eye-open-icon-path",     help="Ruta al SVG del icono de ojo abierto (relativa a assets/)")
    create_parser.add_argument("--eye-closed-icon-path",   help="Ruta al SVG del icono de ojo cerrado (relativa a assets/)")
    create_parser.add_argument("--close-icon-path",        help="Ruta al SVG del icono de cerrar (relativa a assets/)")
    create_parser.add_argument("--minimize-icon-path",     help="Ruta al SVG del icono de minimizar (relativa a assets/)")
    create_parser.add_argument("--moon-icon-path",         help="Ruta al SVG del icono de luna / modo oscuro (relativa a assets/)")
    create_parser.add_argument("--sun-icon-path",          help="Ruta al SVG del icono de sol / modo claro (relativa a assets/)")
    # Labels
    create_parser.add_argument("--label-color",            help="Color de los labels ('#RRGGBB')")
    create_parser.add_argument("--label-weight",           type=int,   help="Peso de fuente de los labels (400, 500, 700)")
    create_parser.add_argument("--label-font-size",        type=float, help="Tamaño de fuente de los labels (pt)")
    create_parser.add_argument("--user-top",               type=float, help="Posición vertical del label Usuario (px lógicos)")
    create_parser.add_argument("--user-padding",           type=float, help="Padding horizontal del bloque usuario (px lógicos)")
    create_parser.add_argument("--user-margin-bottom",     type=float, help="Separación entre label y input usuario (px lógicos)")
    create_parser.add_argument("--pass-top",               type=float, help="Posición vertical del label Contraseña (px lógicos)")
    create_parser.add_argument("--pass-padding",           type=float, help="Padding horizontal del bloque contraseña (px lógicos)")
    create_parser.add_argument("--pass-margin-bottom",     type=float, help="Separación entre label y input contraseña (px lógicos)")
    # Botón
    create_parser.add_argument("--btn-color",              help="Color de fondo del botón ('#RRGGBB')")
    create_parser.add_argument("--btn-hover-color",        help="Color de fondo del botón al hover ('#RRGGBB')")
    create_parser.add_argument("--btn-text-color",         help="Color del texto del botón ('#RRGGBB')")
    create_parser.add_argument("--btn-text-weight",        type=int,   help="Peso de fuente del texto del botón")
    create_parser.add_argument("--btn-text-size",          type=float, help="Tamaño de fuente del texto del botón (pt)")
    create_parser.add_argument("--btn-top",                type=float, help="Posición vertical del botón (px lógicos)")
    create_parser.add_argument("--btn-height",             type=float, help="Alto del botón (px lógicos)")
    create_parser.add_argument("--btn-padding",            type=float, help="Padding horizontal del botón (px lógicos)")
    create_parser.add_argument("--btn-border-radius",      type=float, help="Radio de esquinas del botón (px lógicos)")
    # Ventana
    create_parser.add_argument("--window-width",           type=int,   help="Ancho total de la ventana en px lógicos (default: 700)")
    create_parser.add_argument("--window-height",          type=int,   help="Alto total de la ventana en px lógicos (default: 494)")
    create_parser.add_argument("--left-panel-width",       type=float, help="Ancho del panel izquierdo en px lógicos (default: 50% del ancho total)")
    create_parser.add_argument("--right-panel-width",      type=float, help="Ancho del panel derecho en px lógicos (el izquierdo toma el resto)")

    # build
    build_parser = subparsers.add_parser("build", help="Compilar en ejecutable nativo")
    build_parser.add_argument("name", help="Nombre de la aplicación")

    # run
    run_parser = subparsers.add_parser("run", help="Ejecutar aplicación")
    run_parser.add_argument("name", help="Nombre de la aplicación")

    # migrate
    migrate_parser = subparsers.add_parser("migrate", help="Crear/actualizar tablas de la base de datos")
    migrate_parser.add_argument("name", help="Nombre de la aplicación")

    # check
    check_parser = subparsers.add_parser("check", help="Verificar configuración del proyecto")
    check_parser.add_argument("name", help="Nombre de la aplicación")

    # shell
    shell_parser = subparsers.add_parser("shell", help="Shell interactivo con contexto del proyecto")
    shell_parser.add_argument("name", help="Nombre de la aplicación")

    args = parser.parse_args()

    if args.command == "create-app":
        create_app(
            args.name,
            args.path,
            args.title_padding_left,
            args.title_padding_right,
            args.title_position_top,
            args.subtitle_padding_left,
            args.subtitle_padding_right,
            args.subtitle_position_top,
            args.title_font_size,
            args.subtitle_font_size,
            args.title_color,
            args.title_weight,
            args.subtitle_color,
            args.subtitle_weight,
            args.logo_size,
            args.logo_top,
            args.logo_path,
            args.secondary_logo_size,
            args.secondary_logo_top,
            args.secondary_logo_path,
            args.user_icon_path,
            args.lock_icon_path,
            args.eye_open_icon_path,
            args.eye_closed_icon_path,
            args.close_icon_path,
            args.minimize_icon_path,
            args.moon_icon_path,
            args.sun_icon_path,
            args.label_color,
            args.label_weight,
            args.label_font_size,
            args.user_top,
            args.user_padding,
            args.user_margin_bottom,
            args.pass_top,
            args.pass_padding,
            args.pass_margin_bottom,
            args.btn_color,
            args.btn_hover_color,
            args.btn_text_color,
            args.btn_text_weight,
            args.btn_text_size,
            args.btn_top,
            args.btn_height,
            args.btn_padding,
            args.btn_border_radius,
            args.window_width,
            args.window_height,
            args.left_panel_width,
            args.right_panel_width,
        )
    elif args.command == "build":
        build_app(args.name)
    elif args.command == "run":
        run_marlok_cmd(args.name, "runapp")
    elif args.command == "migrate":
        run_marlok_cmd(args.name, "migrate")
    elif args.command == "check":
        run_marlok_cmd(args.name, "check")
    elif args.command == "shell":
        run_marlok_cmd(args.name, "shell")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

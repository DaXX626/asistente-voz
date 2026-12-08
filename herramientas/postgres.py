# herramientas/postgres.py
import re
from psycopg2 import sql

IDENT = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]{0,62}$")
TIPO_OK = re.compile(
    r"^(INTEGER|BIGINT|SMALLINT|SERIAL|NUMERIC\(\d{1,2},\d{1,2}\)|NUMERIC|"
    r"VARCHAR\(\d{1,4}\)|TEXT|DATE|TIMESTAMP|BOOLEAN|REAL|DOUBLE PRECISION)$",
    re.IGNORECASE,
)
MODIFICADORES = ["PRIMARY KEY", "NOT NULL", "UNIQUE"]


def _separar_tipo_y_mods(texto: str) -> tuple[str, list[str]]:
    """Separa 'VARCHAR(100) NOT NULL' en ('VARCHAR(100)', ['NOT NULL'])."""
    mods = []
    for mod in MODIFICADORES:
        patron = rf"\s+{mod}\b"
        if re.search(patron, texto, re.IGNORECASE):
            mods.append(mod)
            texto = re.sub(patron, "", texto, flags=re.IGNORECASE)
    return texto.strip().upper(), mods


class HerramientasPostgres:
    def __init__(self, gestor):
        self.g = gestor  # instancia de GestorPostgres

    def cambiar_base_datos(self, nombre: str) -> str:
        """Cambia la conexión activa a otra base de datos de PostgreSQL."""
        return self.g.conectar(nombre)

    def consultar_bases(self) -> str:
        """Lista las bases de datos disponibles en PostgreSQL."""
        return self.g.listar_bases_datos()

    def crear_base_datos(self, nombre: str) -> str:
        """Crea una base de datos nueva en PostgreSQL. No cambia a ella; para entrar usa cambiar_base_datos."""
        if not IDENT.match(nombre):
            return "Nombre de base de datos no válido. Usa solo letras, números y guion bajo."
        conexion = self.g.conexion_admin()
        try:
            with conexion.cursor() as cur:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nombre.lower())))
        except Exception as e:
            return f"No pude crear la base de datos: {e}"
        finally:
            conexion.close()
        return f"Base de datos {nombre.lower()} creada."

    def ver_tablas(self) -> str:
        """Lista las tablas de la base de datos activa."""
        return self.g.listar_tablas_actuales()

    def crear_tabla(self, nombre_tabla: str, columnas: list[str]) -> str:
        """Crea una tabla en la base activa. Cada columna es 'nombre TIPO' y opcionalmente
        'PRIMARY KEY', 'NOT NULL' o 'UNIQUE'. Ejemplo: ['codigo INTEGER PRIMARY KEY',
        'nombre VARCHAR(100) NOT NULL', 'precio NUMERIC(10,2)']. Tipos permitidos: INTEGER,
        BIGINT, SMALLINT, SERIAL, NUMERIC(p,s), VARCHAR(n), TEXT, DATE, TIMESTAMP, BOOLEAN, REAL."""
        if not IDENT.match(nombre_tabla):
            return "Nombre de tabla no válido."
        if not columnas:
            return "Necesito al menos una columna para crear la tabla."

        definiciones = []
        for col in columnas:
            partes = col.strip().split(maxsplit=1)
            if len(partes) < 2:
                return f"Columna mal definida: '{col}'. Usa el formato 'nombre TIPO'."
            nombre, resto = partes[0], partes[1]
            if not IDENT.match(nombre):
                return f"Nombre de columna no válido: {nombre}"

            tipo, mods = _separar_tipo_y_mods(resto)
            if not TIPO_OK.match(tipo):
                return f"Tipo no permitido en '{nombre}': {tipo}"

            partes_sql = [sql.SQL("{} {}").format(sql.Identifier(nombre.lower()), sql.SQL(tipo))]
            for mod in mods:
                partes_sql.append(sql.SQL(" " + mod))
            definiciones.append(sql.SQL("").join(partes_sql))

        consulta = sql.SQL("CREATE TABLE {} ({})").format(
            sql.Identifier(nombre_tabla.lower()),
            sql.SQL(", ").join(definiciones),
        )
        try:
            with self.g.conexion.cursor() as cur:
                cur.execute(consulta)
        except Exception as e:
            return f"No pude crear la tabla: {e}"
        return f"Tabla {nombre_tabla.lower()} creada en {self.g.db_actual}."

    def lista(self) -> list:
        """Devuelve las funciones de esta clase para registrarlas en Gemini."""
        return [
            self.cambiar_base_datos,
            self.consultar_bases,
            self.crear_base_datos,
            self.ver_tablas,
            self.crear_tabla,
        ]
# gestor_postgres.py
import psycopg2
from config import PG_HOST, PG_PORT, PG_USER, PG_PASSWORD, PG_DB_INICIAL


class GestorPostgres:
    def __init__(self):
        self.conexion = None
        self.db_actual = None
        self.conectar(PG_DB_INICIAL)

    def _abrir(self, nombre_db: str):
        c = psycopg2.connect(
            host=PG_HOST, port=PG_PORT, database=nombre_db,
            user=PG_USER, password=PG_PASSWORD,
        )
        c.autocommit = True
        return c

    def conectar(self, nombre_db: str) -> str:
        nombre_db = nombre_db.strip().lower()
        try:
            if self.conexion and not self.conexion.closed:
                self.conexion.close()
            self.conexion = self._abrir(nombre_db)
            self.db_actual = nombre_db
            self._inicializar_tablas()
            return f"Conectado a {nombre_db}."
        except psycopg2.OperationalError:
            return f"No pude conectarme a {nombre_db}."

    def conexion_admin(self):
        """Conexión a la base 'postgres', necesaria para CREATE DATABASE."""
        return self._abrir("postgres")

    def _inicializar_tablas(self):
        with self.conexion.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS historial_comandos (
                    id SERIAL PRIMARY KEY,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    comando TEXT,
                    detalle TEXT
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS notas_rapidas (
                    id SERIAL PRIMARY KEY,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    contenido TEXT
                );
            """)

    def listar_bases_datos(self) -> str:
        with self.conexion_admin() as conexion:
            with conexion.cursor() as cur:
                cur.execute("SELECT datname FROM pg_database WHERE datistemplate = false;")
                bases = [fila[0] for fila in cur.fetchall()]
        return "Bases disponibles: " + ", ".join(bases)

    def listar_tablas_actuales(self) -> str:
        with self.conexion.cursor() as cur:
            cur.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'public';
            """)
            tablas = [f[0] for f in cur.fetchall()]
        return f"Tablas en {self.db_actual}: " + ", ".join(tablas)

    def registrar_historial(self, comando: str, detalle: str):
        if not self.conexion or self.conexion.closed:
            return
        with self.conexion.cursor() as cur:
            cur.execute(
                "INSERT INTO historial_comandos (comando, detalle) VALUES (%s, %s);",
                (comando, detalle),
            )

    def guardar_nota(self, texto: str) -> str:
        with self.conexion.cursor() as cur:
            cur.execute("INSERT INTO notas_rapidas (contenido) VALUES (%s);", (texto,))
        return f"Nota guardada en {self.db_actual}."

    def leer_notas(self) -> str:
        with self.conexion.cursor() as cur:
            cur.execute("SELECT contenido FROM notas_rapidas ORDER BY id DESC LIMIT 5;")
            filas = cur.fetchall()
        if not filas:
            return f"No hay notas en {self.db_actual}."
        return f"Últimas notas en {self.db_actual}: " + "; ".join(f[0] for f in filas)
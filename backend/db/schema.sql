-- backend/db/schema.sql
-- Esquema PostgreSQL del backend "limpio".
-- Contrato de datos: tools/mock_api/documentos.json (el JSON usa camelCase; SQL usa snake_case).
-- Idempotente: se puede ejecutar repetidamente con `psql -f backend/db/schema.sql`.
-- Convencion: tablas en plural, columnas en singular, indices idx_<tabla>_<columna>.

CREATE TABLE IF NOT EXISTS usuarios (
    id            SERIAL      PRIMARY KEY,
    usuario       VARCHAR(80) UNIQUE NOT NULL,
    password_hash TEXT        NOT NULL,
    rol           VARCHAR(20) NOT NULL CHECK (rol IN ('admin', 'cliente')),
    activo        BOOLEAN     NOT NULL DEFAULT true
);

CREATE TABLE IF NOT EXISTS documentos (
    id                BIGINT  PRIMARY KEY,
    usuario_id        BIGINT  NOT NULL,
    propietario       TEXT    NOT NULL,
    categoria         TEXT    NOT NULL,
    titulo            TEXT    NOT NULL,
    estado            TEXT    NOT NULL,
    version_actual    INTEGER NOT NULL,
    fecha_vencimiento TEXT    NULL,
    dependencia       TEXT    NOT NULL,
    archivo_nombre    TEXT    NULL
);

-- Indices para JOIN/FK y filtros por estado, segun el acceso esperado de la API.
CREATE INDEX IF NOT EXISTS idx_documentos_usuario_id ON documentos (usuario_id);
CREATE INDEX IF NOT EXISTS idx_documentos_estado     ON documentos (estado);

-- Nota de diseno: no se anade FK de documentos.usuario_id a usuarios.id porque
-- el dataset semilla reproduce literalmente el mock (usuarioId 3 y 7 no tienen
-- usuario demo). El indice idx_documentos_usuario_id cubre los JOINs.
-- Las fechas del JSON se conservan como TEXT (ISO 8601) para no alterar el contrato JSON.

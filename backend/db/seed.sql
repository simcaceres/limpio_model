-- backend/db/seed.sql
-- Seed idempotente para el backend "limpio". Ejecutar despues de schema.sql:
--   psql -f backend/db/seed.sql
-- Los VALUES reproducen exactamente los 6 registros de tools/mock_api/documentos.json.
-- Mapeo de nombres JSON -> columnas SQL (contrato JSON intacto, SQL en snake_case):
--   id -> id | usuarioId -> usuario_id | propietario -> propietario
--   categoria -> categoria | titulo -> titulo | estado -> estado
--   versionActual -> version_actual | fechaVencimiento -> fecha_vencimiento
--   dependencia -> dependencia | archivoNombre -> archivo_nombre

BEGIN;

-- Usuarios demo (SOLO entorno local/desarrollo; no son secretos reales).
-- password_hash usa PBKDF2-HMAC-SHA256 estandar con formato:
--   pbkdf2_sha256$<iteraciones>$<salt_b64>$<digest_b64>
--   iteraciones = 200000
--   salt (ASCII) = "limpio-demo-salt"  -> base64: bGltcGlvLWRlbW8tc2FsdA==
--   admin   / admin123   -> G1fy/nphxh6bIFXGBfFuTuleyvzClO21vVE1/JW/k3g=
--   cliente / cliente123 -> tuFfWPjUObQW9Vf9seGiOg/jR/mZKKdju3TVq6Hjp8I=
-- El agente de API puede mantener este esquema o reemplazar/gestionar estos
-- hashes al arrancar con el esquema que decida; son credenciales de demo.
INSERT INTO usuarios (id, usuario, password_hash, rol, activo) VALUES
    (1, 'admin',   'pbkdf2_sha256$200000$bGltcGlvLWRlbW8tc2FsdA==$G1fy/nphxh6bIFXGBfFuTuleyvzClO21vVE1/JW/k3g=', 'admin',    true),
    (2, 'cliente', 'pbkdf2_sha256$200000$bGltcGlvLWRlbW8tc2FsdA==$tuFfWPjUObQW9Vf9seGiOg/jR/mZKKdju3TVq6Hjp8I=', 'cliente', true)
ON CONFLICT DO NOTHING;

-- Mantener la secuencia de usuarios.id sincronizada tras el seed de ids explicitos.
SELECT setval(pg_get_serial_sequence('usuarios', 'id'), GREATEST((SELECT COALESCE(MAX(id), 1) FROM usuarios), 1));

-- Documentos del contrato JSON (id, usuarioId, propietario, categoria, titulo,
-- estado, versionActual, fechaVencimiento, dependencia, archivoNombre).
INSERT INTO documentos (id, usuario_id, propietario, categoria, titulo, estado, version_actual, fecha_vencimiento, dependencia, archivo_nombre) VALUES
    (1, 1, 'Ana Pérez',    'CONTRATO',             'Contrato de trabajo 2026',                 'VIGENTE',           1, '2026-12-31', 'Atención Primaria', 'contrato_ana_perez_2026.pdf'),
    (2, 1, 'Ana Pérez',    'LICENCIA_MEDICA',      'Licencia médica marzo',                    'VIGENTE',           1, '2027-03-20', 'Atención Primaria', NULL),
    (3, 2, 'Bruno Díaz',   'CERTIFICADO',          'Certificado de antigüedad',                'APROBADO',          2, NULL,         'Atención Primaria', 'certificado_antiguedad_bruno_diaz.pdf'),
    (4, 3, 'Carla Soto',   'PERMISO',              'Solicitud de permiso administrativo',       'PENDIENTE_REVISION', 1, NULL,     'Recursos Humanos',  NULL),
    (5, 1, 'Ana Pérez',    'ANTECEDENTE_SENSIBLE', 'Antecedente personal reservado',           'VIGENTE',           1, NULL,         'Atención Primaria', NULL),
    (6, 7, 'Gabriela Paz', 'REPORTE',              'Reporte de cumplimiento documental Q1',    'VIGENTE',           1, NULL,         'Hospital Base',     'reporte_cumplimiento_q1.pdf')
ON CONFLICT DO NOTHING;

COMMIT;

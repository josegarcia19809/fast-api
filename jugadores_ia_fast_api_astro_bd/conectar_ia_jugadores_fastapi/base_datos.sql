CREATE DATABASE IF NOT EXISTS mundial_fifa_2026
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE mundial_fifa_2026;

CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(60) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Contraseña inicial: admin (hash PBKDF2-SHA256, no texto plano).
INSERT IGNORE INTO usuarios (usuario, password) VALUES
('admin', 'pbkdf2_sha256$600000$5cf9c09755c29c4a4ed9c2b7b6216261$cP1Rps8c+BKK2Et3MWnbxu/bUkpqiojFsSz44AFU1lw=');

-- Las tablas conversaciones y mensajes se crean automáticamente
-- al iniciar la aplicación mediante database.py.

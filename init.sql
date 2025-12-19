CREATE TABLE IF NOT EXISTS cbo_grande_grupo (
    codigo VARCHAR(2) PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    descricao TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

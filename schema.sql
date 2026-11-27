-- Esquema SQLite de la Tienda de Tenis por Pedido.
CREATE TABLE IF NOT EXISTS tenis (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  marca TEXT NOT NULL,
  modelo TEXT NOT NULL,
  descripcion TEXT NOT NULL DEFAULT '',
  precio REAL NOT NULL DEFAULT 0,
  tallas TEXT NOT NULL DEFAULT '25,26,27,28,29,30',
  color TEXT NOT NULL DEFAULT '#3b82f6',
  activo INTEGER NOT NULL DEFAULT 1,
  es_ejemplo INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS pedidos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  folio TEXT NOT NULL UNIQUE,
  tenis_id INTEGER NOT NULL,
  modelo TEXT NOT NULL,
  marca TEXT NOT NULL,
  talla TEXT NOT NULL,
  precio_unitario REAL NOT NULL,
  cantidad INTEGER NOT NULL DEFAULT 1,
  total REAL NOT NULL,
  cliente_nombre TEXT NOT NULL,
  cliente_contacto TEXT NOT NULL,
  comentarios TEXT NOT NULL DEFAULT '',
  estado TEXT NOT NULL DEFAULT 'pendiente',
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_pedidos_folio ON pedidos(folio);
CREATE INDEX IF NOT EXISTS idx_pedidos_estado ON pedidos(estado);
CREATE INDEX IF NOT EXISTS idx_tenis_marca ON tenis(marca);

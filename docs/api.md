# API Dokümantasyonu

## REST API Endpoints

### Bağlantılar

#### GET /api/connections
Tüm kaydedilmiş bağlantıları listeler.

**Response:**
```json
[
  {
    "name": "local_postgres",
    "type": "postgresql",
    "created_at": "2026-01-09T10:30:00"
  }
]
```

#### POST /api/connections
Yeni bağlantı oluşturur.

**Request:**
```json
{
  "name": "local_postgres",
  "type": "postgresql",
  "config": {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "password",
    "database": "postgres"
  }
}
```

#### POST /api/connections/<name>/test
Bağlantıyı test eder.

**Response:**
```json
{
  "status": "success",
  "message": "Connection successful"
}
```

#### GET /api/connections/<name>/databases
Bağlantıdaki veritabanlarını listeler.

**Response:**
```json
["postgres", "testdb", "mydb"]
```

#### GET /api/connections/<name>/tables?database=<db_name>
Veritabanındaki tabloları listeler.

**Response:**
```json
["users", "orders", "products"]
```

### Docker

#### POST /api/docker/install
Docker ile veritabanı kurar.

**Request:**
```json
{
  "type": "postgresql",
  "port": 5432,
  "password": "postgres"
}
```

#### GET /api/docker/containers
Tüm database container'larını listeler.

**Response:**
```json
[
  {
    "name": "db-postgresql",
    "status": "Up 2 hours",
    "running": true
  }
]
```

## WebSocket Events

### connect
Sunucuya bağlanıldığında tetiklenir.

### status
Sunucu durum mesajları.

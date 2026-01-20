"""
Database Manager - Core Module
Multi-database management and connection handling
"""

import sqlite3
import json
from typing import Dict, List, Optional, Tuple, Any
from abc import ABC, abstractmethod
from datetime import datetime


class DatabaseAdapter(ABC):
    """Abstract base class for database adapters"""
    
    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """Test database connection"""
        pass
    
    @abstractmethod
    def list_databases(self) -> List[str]:
        """List all databases"""
        pass
    
    @abstractmethod
    def list_tables(self, database: str) -> List[str]:
        """List tables in a database"""
        pass
    
    @abstractmethod
    def execute_query(self, query: str, database: Optional[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """Execute a query and return results"""
        pass


class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL database adapter"""
    
    def __init__(self):
        self.connection = None
    
    def connect(self, host: str = "localhost", port: int = 5432, 
                user: str = "postgres", password: str = "", 
                database: str = "postgres") -> bool:
        """Connect to PostgreSQL"""
        try:
            import psycopg2
            self.connection = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            return True
        except ImportError:
            return False
        except Exception as e:
            print(f"PostgreSQL connection error: {e}")
            return False
    
    def list_databases(self) -> List[str]:
        """List PostgreSQL databases"""
        if not self.connection:
            return []
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT datname FROM pg_database WHERE datistemplate = false;")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing databases: {e}")
            return []
    
    def list_tables(self, database: str) -> List[str]:
        """List tables in PostgreSQL database"""
        if not self.connection:
            return []
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing tables: {e}")
            return []
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """Execute query on PostgreSQL"""
        if not self.connection:
            return [], "Not connected"
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                results = [dict(zip(columns, row)) for row in rows]
                return results, None
            else:
                self.connection.commit()
                return [], None
        except Exception as e:
            return [], str(e)


class MySQLAdapter(DatabaseAdapter):
    """MySQL database adapter"""
    
    def __init__(self):
        self.connection = None
    
    def connect(self, host: str = "localhost", port: int = 3306,
                user: str = "root", password: str = "",
                database: str = "mysql") -> bool:
        """Connect to MySQL"""
        try:
            import pymysql
            self.connection = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            return True
        except ImportError:
            raise Exception("pymysql kütüphanesi yüklü değil. 'pip install pymysql' komutu ile yükleyin.")
        except Exception as e:
            # Check if it's a pymysql error
            error_str = str(e)
            if "2003" in error_str or "Can't connect" in error_str:
                raise Exception(f"MySQL sunucusuna bağlanılamıyor. Sunucu çalışıyor mu? (Host: {host}, Port: {port})")
            elif "1045" in error_str or "Access denied" in error_str:
                raise Exception(
                    f"Kullanıcı adı veya şifre hatalı. (User: {user})\n"
                    f"💡 Çözüm:\n"
                    f"   - Şifre varsa doğru şifreyi girin\n"
                    f"   - Şifre yoksa alanı boş bırakın\n"
                    f"   - Docker MySQL kullanıyorsanız: Kurulum sırasında belirlediğiniz şifreyi girin (varsayılan: 'root')\n"
                    f"   - Yerel MySQL kullanıyorsanız: MySQL şifrenizi kontrol edin"
                )
            elif "1049" in error_str or "Unknown database" in error_str:
                raise Exception(f"Veritabanı bulunamadı: {database}")
            else:
                raise Exception(f"MySQL bağlantı hatası: {error_str}")
    
    def list_databases(self) -> List[str]:
        """List MySQL databases"""
        if not self.connection:
            return []
        try:
            cursor = self.connection.cursor()
            cursor.execute("SHOW DATABASES")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing databases: {e}")
            return []
    
    def list_tables(self, database: str) -> List[str]:
        """List tables in MySQL database"""
        if not self.connection:
            return []
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"USE {database}")
            cursor.execute("SHOW TABLES")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing tables: {e}")
            return []
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """Execute query on MySQL"""
        if not self.connection:
            return [], "Not connected"
        try:
            cursor = self.connection.cursor()
            if database:
                cursor.execute(f"USE {database}")
            cursor.execute(query)
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                results = [dict(zip(columns, row)) for row in rows]
                return results, None
            else:
                self.connection.commit()
                return [], None
        except Exception as e:
            return [], str(e)


class SQLiteAdapter(DatabaseAdapter):
    """SQLite database adapter"""
    
    def __init__(self):
        self.connection = None
        self.db_path = None
    
    def connect(self, path: str = ":memory:") -> bool:
        """Connect to SQLite"""
        try:
            self.db_path = path
            self.connection = sqlite3.connect(path)
            return True
        except Exception as e:
            print(f"SQLite connection error: {e}")
            return False
    
    def list_databases(self) -> List[str]:
        """SQLite doesn't have multiple databases"""
        return [self.db_path] if self.db_path else []
    
    def list_tables(self, database: str = None) -> List[str]:
        """List tables in SQLite database"""
        if not self.connection:
            return []
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing tables: {e}")
            return []
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """Execute query on SQLite"""
        if not self.connection:
            return [], "Not connected"
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                results = [dict(zip(columns, row)) for row in rows]
                return results, None
            else:
                self.connection.commit()
                return [], None
        except Exception as e:
            return [], str(e)


class RedisAdapter(DatabaseAdapter):
    """Redis adapter"""
    
    def __init__(self):
        self.connection = None
    
    def connect(self, host: str = "localhost", port: int = 6379,
                password: str = "", db: int = 0) -> bool:
        """Connect to Redis"""
        try:
            import redis
            self.connection = redis.Redis(
                host=host,
                port=port,
                password=password if password else None,
                db=db,
                decode_responses=True
            )
            # Test connection
            self.connection.ping()
            return True
        except ImportError:
            return False
        except Exception as e:
            print(f"Redis connection error: {e}")
            return False
    
    def list_databases(self) -> List[str]:
        """Redis doesn't have traditional databases"""
        return ["db0", "db1", "db2", "db3", "db4", "db5", "db6", "db7", "db8", "db9", "db10", "db11", "db12", "db13", "db14", "db15"]
    
    def list_tables(self, database: str = None) -> List[str]:
        """List Redis keys (as tables)"""
        if not self.connection:
            return []
        try:
            keys = self.connection.keys("*")
            return [key for key in keys[:100]]  # Limit to 100 keys
        except Exception as e:
            print(f"Error listing keys: {e}")
            return []
    
    def execute_query(self, query: str, database: Optional[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """Execute Redis command"""
        if not self.connection:
            return [], "Bağlantı yok"
        try:
            # Parse Redis command
            parts = query.strip().split()
            if not parts:
                return [], "Komut boş"
            
            command = parts[0].upper()
            
            # KEYS command
            if command == "KEYS":
                pattern = parts[1] if len(parts) > 1 else "*"
                keys = self.connection.keys(pattern)
                return [{"key": key} for key in keys[:50]], None
            
            # GET command
            elif command == "GET" and len(parts) > 1:
                value = self.connection.get(parts[1])
                return [{"key": parts[1], "value": value}], None
            
            # SET command
            elif command == "SET" and len(parts) > 2:
                self.connection.set(parts[1], " ".join(parts[2:]))
                return [{"message": f"Key '{parts[1]}' başarıyla kaydedildi"}], None
            
            # DEL command
            elif command == "DEL" and len(parts) > 1:
                count = self.connection.delete(*parts[1:])
                return [{"message": f"{count} key silindi"}], None
            
            # EXISTS command
            elif command == "EXISTS" and len(parts) > 1:
                exists = self.connection.exists(*parts[1:])
                return [{"exists": exists, "keys_checked": len(parts) - 1}], None
            
            # TYPE command
            elif command == "TYPE" and len(parts) > 1:
                key_type = self.connection.type(parts[1])
                return [{"key": parts[1], "type": key_type}], None
            
            # TTL command
            elif command == "TTL" and len(parts) > 1:
                ttl = self.connection.ttl(parts[1])
                return [{"key": parts[1], "ttl": ttl}], None
            
            # HGETALL command (Hash)
            elif command == "HGETALL" and len(parts) > 1:
                hash_data = self.connection.hgetall(parts[1])
                return [{"key": parts[1], "hash": hash_data}], None
            
            # LRANGE command (List)
            elif command == "LRANGE" and len(parts) > 1:
                start = int(parts[2]) if len(parts) > 2 else 0
                end = int(parts[3]) if len(parts) > 3 else -1
                items = self.connection.lrange(parts[1], start, end)
                return [{"key": parts[1], "items": items}], None
            
            # SMEMBERS command (Set)
            elif command == "SMEMBERS" and len(parts) > 1:
                members = self.connection.smembers(parts[1])
                return [{"key": parts[1], "members": list(members)}], None
            
            # ZRANGE command (Sorted Set)
            elif command == "ZRANGE" and len(parts) > 1:
                start = int(parts[2]) if len(parts) > 2 else 0
                end = int(parts[3]) if len(parts) > 3 else -1
                items = self.connection.zrange(parts[1], start, end, withscores=True)
                return [{"key": parts[1], "items": [{"member": m, "score": s} for m, s in items]}], None
            
            # INFO command
            elif command == "INFO":
                info = self.connection.info()
                return [{"info": info}], None
            
            # PING command
            elif command == "PING":
                result = self.connection.ping()
                return [{"message": "PONG" if result else "Connection failed"}], None
            
            # Try to execute as generic Redis command
            else:
                # Try eval for complex commands
                try:
                    result = self.connection.execute_command(*parts)
                    if isinstance(result, (list, tuple)):
                        return [{"result": list(result)}], None
                    elif isinstance(result, dict):
                        return [{"result": result}], None
                    else:
                        return [{"result": result}], None
                except Exception as e:
                    return [], f"Desteklenmeyen Redis komutu: {command}. Desteklenen komutlar: KEYS, GET, SET, DEL, EXISTS, TYPE, TTL, HGETALL, LRANGE, SMEMBERS, ZRANGE, INFO, PING"
        except Exception as e:
            return [], f"Redis komut hatası: {str(e)}"


class DatabaseManager:
    """Main database manager class"""
    
    def __init__(self):
        self.adapters = {
            "postgresql": PostgreSQLAdapter(),
            "mysql": MySQLAdapter(),
            "sqlite": SQLiteAdapter(),
            "redis": RedisAdapter()
        }
        self.connections = {}  # Store connection configs
    
    def get_adapter(self, db_type: str) -> Optional[DatabaseAdapter]:
        """Get database adapter by type"""
        return self.adapters.get(db_type.lower())
    
    def test_connection(self, db_type: str, **kwargs) -> Tuple[bool, Optional[str]]:
        """Test database connection"""
        adapter = self.get_adapter(db_type)
        if not adapter:
            return False, f"Desteklenmeyen veritabanı tipi: {db_type}"
        
        try:
            success = adapter.connect(**kwargs)
            if success:
                return True, None
            else:
                return False, "Bağlantı başarısız oldu"
        except Exception as e:
            return False, str(e)
    
    def save_connection(self, name: str, db_type: str, config: Dict) -> bool:
        """Save connection configuration"""
        try:
            self.connections[name] = {
                "type": db_type,
                "config": config,
                "created_at": datetime.now().isoformat()
            }
            return True
        except Exception as e:
            print(f"Error saving connection: {e}")
            return False
    
    def get_connection(self, name: str) -> Optional[Dict]:
        """Get saved connection configuration"""
        return self.connections.get(name)
    
    def list_connections(self) -> List[str]:
        """List all saved connections"""
        return list(self.connections.keys())

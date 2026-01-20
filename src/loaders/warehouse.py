"""
Data Warehouse Loader - HUMAN WRITTEN

This module handles loading transformed data into the data warehouse.
It manages database connections, transactions, and batch operations.

Dependencies:
- src/core/config.py (imports: get_config, DatabaseConfig)

Last Review: 2024-01-14
Owner: Data Platform Team
"""

from typing import Dict, Any, List, Optional
from contextlib import contextmanager
from datetime import datetime

from src.core.config import get_config, DatabaseConfig


class WarehouseLoader:
    """
    Loads normalized data into the data warehouse.

    Features:
    - Batch inserts for performance
    - Transaction management
    - Upsert support (insert or update)
    - Load tracking and checkpointing
    """

    def __init__(self, config: Optional[DatabaseConfig] = None):
        """Initialize the warehouse loader with database configuration."""
        self.config = config or get_config().database
        self._engine = None
        self._connection = None

    def connect(self) -> None:
        """Establishes database connection."""
        # In production: use SQLAlchemy engine
        # For demo: simulated connection
        print(f"Connecting to {self.config.host}:{self.config.port}/{self.config.database}")
        self._connection = True

    def disconnect(self) -> None:
        """Closes database connection."""
        if self._connection:
            print("Disconnecting from database")
            self._connection = None

    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        if not self._connection:
            self.connect()

        try:
            yield
            print("Transaction committed")
        except Exception as e:
            print(f"Transaction rolled back: {e}")
            raise

    def load(
        self,
        table_name: str,
        records: List[Dict[str, Any]],
        batch_size: Optional[int] = None
    ) -> int:
        """
        Loads records into a warehouse table.

        Args:
            table_name: Target table name
            records: List of records to insert
            batch_size: Number of records per batch (default from config)

        Returns:
            Number of records loaded
        """
        if not records:
            return 0

        batch_size = batch_size or get_config().batch_size
        total_loaded = 0

        with self.transaction():
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                self._insert_batch(table_name, batch)
                total_loaded += len(batch)
                print(f"Loaded batch {i // batch_size + 1}: {len(batch)} records")

        return total_loaded

    def upsert(
        self,
        table_name: str,
        records: List[Dict[str, Any]],
        key_columns: List[str],
        batch_size: Optional[int] = None
    ) -> Dict[str, int]:
        """
        Upserts records into a warehouse table (insert or update on conflict).

        Args:
            table_name: Target table name
            records: List of records to upsert
            key_columns: Columns that form the unique key
            batch_size: Number of records per batch

        Returns:
            Dict with 'inserted' and 'updated' counts
        """
        if not records:
            return {"inserted": 0, "updated": 0}

        batch_size = batch_size or get_config().batch_size
        results = {"inserted": 0, "updated": 0}

        with self.transaction():
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                batch_results = self._upsert_batch(table_name, batch, key_columns)
                results["inserted"] += batch_results["inserted"]
                results["updated"] += batch_results["updated"]

        return results

    def _insert_batch(self, table_name: str, batch: List[Dict[str, Any]]) -> None:
        """Inserts a batch of records into the table."""
        # In production: use SQLAlchemy bulk insert
        # For demo: simulated insert
        if batch:
            columns = list(batch[0].keys())
            print(f"INSERT INTO {self.config.schema}.{table_name} ({', '.join(columns)}) VALUES ...")

    def _upsert_batch(
        self,
        table_name: str,
        batch: List[Dict[str, Any]],
        key_columns: List[str]
    ) -> Dict[str, int]:
        """Upserts a batch of records."""
        # In production: use ON CONFLICT DO UPDATE
        # For demo: simulated upsert
        print(f"UPSERT INTO {self.config.schema}.{table_name} ON CONFLICT ({', '.join(key_columns)}) ...")
        return {"inserted": len(batch), "updated": 0}

    def truncate_table(self, table_name: str) -> None:
        """Truncates a table (removes all rows)."""
        with self.transaction():
            print(f"TRUNCATE TABLE {self.config.schema}.{table_name}")

    def get_load_status(self, table_name: str) -> Dict[str, Any]:
        """Returns loading statistics for a table."""
        return {
            "table": f"{self.config.schema}.{table_name}",
            "last_load": datetime.utcnow().isoformat(),
            "row_count": 0,  # Would query COUNT(*) in production
            "status": "ready"
        }

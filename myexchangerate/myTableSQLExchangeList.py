"""SQLite table helper for storing currency symbols and exchange rates."""

__title__: str = "myTableSQLExchangeList"
__version__: str = "0.1.0"
__author__: str = "Oliver Rudow"
__copyright__: str = "Copyright 2026, Brain Center Höfen"

import dataclasses
import sqlite3

from mydatabase import myTableSQL
from myexchangerate import myExchangeDefinition


@dataclasses.dataclass(init=False)
class MyTableSQLExchangeList(myTableSQL.MyTableSQL):
    """Configure and write the exchange-rate table using an SQLite connection.

    The table and column definitions are taken from
    :mod:`myexchangerate.myExchangeDefinition`.
    """

    _str_orders_list_name: str = dataclasses.field(repr=False, default='')

    _dict_table_settings: dict[str, tuple] = dataclasses.field(
        repr=False, default_factory=dict
    )

    # column indices
    _int_exchange_list_currency_symbol_column_index: int = dataclasses.field(repr=False, default=0)
    _int_exchange_list_exchange_rate_column_index: int = dataclasses.field(repr=False, default=0)

    # column names
    _str_exchange_list_currency_symbol_column_name: str = dataclasses.field(repr=False, default='')
    _str_exchange_list_exchange_rate_column_name: str = dataclasses.field(repr=False, default='')

    _list_all_isin: list[str] = dataclasses.field(repr=False, default_factory=list)

    def __init__(
        self,
        the_sql_connection: sqlite3.Connection,
        the_sql_cursor: sqlite3.Cursor,
    ) -> None:
        """Set up the exchange table, creating it when it is unavailable."""
        super().__init__(the_sql_connection, the_sql_cursor)

        self._dict_table_settings = {}

        # Configure the table from the shared database definitions.
        self.set_sql_data_base_schema(myExchangeDefinition.STR_DATA_BASE_SCHEMA_NAME)
        self.set_table_name(myExchangeDefinition.STR_DATA_BASE_TABLE_NAME)

        for column_definition in (
            myExchangeDefinition.TUPLE_EXCHANGE_CURRENCY_SYMBOL,
            myExchangeDefinition.TUPLE_EXCHANGE_EXCHANGE_RATE,
        ):
            column_name = column_definition[self._index_tuple.OPTION_NAME]
            column_settings = column_definition[self._index_tuple.DATA_CONTENT]
            self._dict_table_settings[column_name] = column_settings

        self.set_dict_table_settings(self._dict_table_settings)

        # Recreate the table if the existing schema is missing required data.
        self._str_some_table_column_name = self.get_column_name_from_dict(
            myExchangeDefinition.TUPLE_EXCHANGE_CURRENCY_SYMBOL)

        self.drop_sql_table()

        self._bool_sql_data_base_table = (self.check_sql_data_base_table_exists() and
                                          self.check_sql_data_base_table_column_name(
                                              self._str_some_table_column_name) and
                                          self.check_sql_data_base_table_is_not_empty())

        self._init_exchange_list_columns()

        if not self._bool_sql_data_base_table:
            self.create_sql_data_base_table()

        self._list_all_distinct_isin = []

    def _init_exchange_list_columns(self) -> None:
        """Cache the configured currency and rate column names and indices."""
        self._str_exchange_list_currency_symbol_column_name = self.get_column_name_from_dict(
            myExchangeDefinition.TUPLE_EXCHANGE_CURRENCY_SYMBOL)

        self._int_exchange_list_currency_symbol_column_index = self.get_column_index_from_list(
            myExchangeDefinition.TUPLE_EXCHANGE_CURRENCY_SYMBOL)

        self._str_exchange_list_exchange_rate_column_name = self.get_column_name_from_dict(
            myExchangeDefinition.TUPLE_EXCHANGE_EXCHANGE_RATE)

        self._int_exchange_list_exchange_rate_column_index = self.get_column_index_from_list(
            myExchangeDefinition.TUPLE_EXCHANGE_EXCHANGE_RATE)

    def set_exchange_rate_table(self, list_tuples: list[tuple]) -> None:
        """Insert currency/rate pairs and commit them to the database.

        Each input tuple must contain a currency symbol followed by its rate.
        """
        sql = (
            f'INSERT INTO {self._str_sql_schema}.{self._str_table_name} '
            f'({self._str_exchange_list_currency_symbol_column_name}, '
            f'{self._str_exchange_list_exchange_rate_column_name}) '
            'VALUES (?, ?)'
        )

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.executemany(sql, list_tuples)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                print(
                    f'---- Operational Error in {__title__}, '
                    f'{self.set_exchange_rate_table.__name__} ----, \n'
                    f'---- the Text {sql} has caused an Error {err} ! ----'
                )
                exit(1)
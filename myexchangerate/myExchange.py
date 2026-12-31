"""Update the configured SQLite currency table with current exchange rates.

This module coordinates the database, the configured currency watch list, and
the public :class:`MyExchangeRate` API client.
"""

__title__: str = "myExchange"
__version__: str = "1.1.0"
__author__: str = "Oliver Rudow"
__email__: str = "oliver.rudow@googlemail.com"
__copyright__: str = "Copyright 2026, Brain Center Höfen"

import dataclasses
from typing import Optional

from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mystaticwatchlist import myStaticWatchList
from mytuple import myTuple

from myexchangerate import myExchangeDefinition, myExchangeRate, myTableSQLExchangeList


# Defaults used by the legacy database integration.
STR_WORKING_DIRECTORY: str = '/Users/oliverrudow/PycharmProjects/Data'
STR_CURRENT_DATA_BASE_FILE_NAME: str = 'shares_data_base.db'
STR_TARGET_DIRECTORY_FOR_SAFETY_COPY: str = '/Users/oliverrudow/Library/Mobile Documents/com~apple~CloudDocs/PycharmProjects/Data'


@dataclasses.dataclass(init=False)
class MyExchange(mySQLDataBase.MySQLDataBase):
    """Load watched currencies, apply rates, and persist them to SQLite.

    The instance owns the database connections opened during initialization.
    Call :meth:`close_exchange` when the update is complete.
    """
    _str_working_directory: str = dataclasses.field(init=False, default_factory=str)

    _str_investments_data_base_file_name: str = dataclasses.field(init=False, default_factory=str)

    _str_target_directory_for_safety_copy: str = dataclasses.field(init=False, default_factory=str)

    # File and database configuration.
    _my_file: myFileBase.MyFileBase = dataclasses.field(
        repr=False, default_factory=myFileBase.MyFileBase
    )

    # Exchange-table columns, cached by index and by name for the SQL helper.
    _int_exchange_list_currency_symbol_column_index: int = dataclasses.field(repr=False, default=0)
    _int_exchange_list_exchange_rate_column_index: int = dataclasses.field(repr=False, default=0)

    _str_exchange_list_currency_symbol_column_name: str = dataclasses.field(repr=False, default='')
    _str_exchange_list_exchange_rate_column_name: str = dataclasses.field(repr=False, default='')

    _list_column_names: list = dataclasses.field(repr=False, default_factory=list)

    _my_table_sql_exchange_list: myTableSQLExchangeList.MyTableSQLExchangeList = dataclasses.field(
        repr=False, default_factory=myTableSQLExchangeList.MyTableSQLExchangeList
    )

    # Currency sources and the API client used to resolve their rates.
    _my_static_watch_list: myStaticWatchList.MyStaticWatchList = dataclasses.field(
        repr=False, default_factory=myStaticWatchList.MyStaticWatchList
    )

    _list_currency_data: list[tuple] = dataclasses.field(repr=False, default_factory=list)

    _my_exchange_rate: myExchangeRate.MyExchangeRate = dataclasses.field(
        repr=False, default_factory=myExchangeRate.MyExchangeRate
    )

    def __init__(
        self,
        str_working_directory: Optional[str] = None,
        str_data_base_filename: Optional[str] = None,
    ) -> None:
        """Open the database and prepare the currency list for updating.

        Optional paths override the package's configured database locations.
        """
        super().__init__()

        # Configure helpers that rely on shared tuple metadata.
        self._index_tuple = myTuple.MyTuple
        self._my_file = myFileBase.MyFileBase()

        # Resolve the database location, using explicit arguments when supplied.
        if str_working_directory is None:
            self._my_file.set_directory(STR_WORKING_DIRECTORY)
        else:
            self._my_file.set_directory(str_working_directory)

        self._str_working_directory = self._my_file.get_directory_name

        if str_data_base_filename is None:
            self._my_file.set_file_name(myExchangeDefinition.STR_DATA_BASE_FILE_NAME)
        else:
            self._my_file.set_file_name(str_data_base_filename)

        # Open the database before constructing its table helper.
        self.set_sql_data_base_name(self._my_file.get_entire_file_name)
        self.set_sql_connection_timeout(myExchangeDefinition.DATA_BASE_TIMEOUT)
        self.set_sql_connection_uri(myExchangeDefinition.DATA_BASE_CONNECTION_URI)
        self.open_sql_data_base()

        self._my_table_sql_exchange_list = myTableSQLExchangeList.MyTableSQLExchangeList(
            self._my_sql_connection,
            self._my_sql_cursor,
        )

        self._list_column_names = self._my_table_sql_exchange_list.get_column_names()
        if not self._list_column_names:
            self._list_column_names = myExchangeDefinition.LIST_EXCHANGE_COLUMN_NAMES

        self._init_exchange_list_column_indices()
        self._init_exchange_list_column_names()

        # Load watched currencies and resolve their rates before persisting.
        self._my_static_watch_list = myStaticWatchList.MyStaticWatchList(
            None,
            self._str_working_directory,
            STR_CURRENT_DATA_BASE_FILE_NAME,
        )
        self._get_currency_symbol_list()
        self._my_exchange_rate = myExchangeRate.MyExchangeRate()
        self._update_currency_symbol_list()

        self._str_target_directory_for_safety_copy = STR_TARGET_DIRECTORY_FOR_SAFETY_COPY
        self._my_file.set_target_directory_for_copy(self._str_target_directory_for_safety_copy)

    def _init_exchange_list_column_indices(self) -> None:
        """Cache the configured currency and rate column positions."""
        self._int_exchange_list_currency_symbol_column_index = self._list_column_names.index(
            myExchangeDefinition.TUPLE_EXCHANGE_CURRENCY_SYMBOL[self._index_tuple.OPTION_NAME])

        self._int_exchange_list_exchange_rate_column_index = self._list_column_names.index(
            myExchangeDefinition.TUPLE_EXCHANGE_EXCHANGE_RATE[self._index_tuple.OPTION_NAME])

    def _init_exchange_list_column_names(self) -> None:
        """Cache the SQL column names corresponding to the configured indices."""
        self._str_exchange_list_currency_symbol_column_name = (
            self._list_column_names)[self._int_exchange_list_currency_symbol_column_index]

        self._str_exchange_list_exchange_rate_column_name = (
            self._list_column_names)[self._int_exchange_list_exchange_rate_column_index]

    def _get_currency_symbol_list(self) -> None:
        """Load the currencies currently present in the static watch list."""
        self._list_currency_data = self._my_static_watch_list.get_list_currencies

    def _update_currency_symbol_list(self) -> None:
        """Replace each watched currency's value with its latest exchange rate.

        Known market-specific symbols are translated to the API's currency code
        before lookup. Missing rates retain the existing fallback value of 1.
        """
        if self._list_currency_data:
            result = 1

            for index, element in enumerate(self._list_currency_data):
                if element[0]:
                    if element[0] in myExchangeDefinition.DICT_LOOKUP_TABLE_CURRENCY_SYMBOL:
                        _symbol = myExchangeDefinition.DICT_LOOKUP_TABLE_CURRENCY_SYMBOL[element[0]]
                    else:
                        _symbol = element[0]

                    result = self._my_exchange_rate.get_exchange_rate(_symbol)
                    if not result:
                        result = 1

                self._list_currency_data[index] = (element[0], result)

    def set_exchange_rate_table(self) -> None:
        """Write the resolved currency/rate pairs to the SQLite table."""
        self._my_table_sql_exchange_list.set_exchange_rate_table(self._list_currency_data)

    def close_exchange(self) -> None:
        """Close the watch-list, table-helper, database, and file resources."""
        self._my_static_watch_list.close_sql_data_base()
        self._my_table_sql_exchange_list.close_sql_data_base()

        self._my_sql_cursor.close()
        self._my_sql_connection.close()

        self._my_file.close()


if __name__ == "__main__":
    my_exchange_list = MyExchange()
    my_exchange_list.set_exchange_rate_table()
    my_exchange_list.close_exchange()

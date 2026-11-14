from sqlalchemy import create_engine, MetaData, Table, inspect

engine = create_engine("sqlite:///./faultpath_migration_test.db")

with engine.begin() as connection:
    connection.exec_driver_sql(
        "ALTER TABLE fault_occurences RENAME TO fault_occurrences"
    )

metadata = MetaData(
    naming_convention={
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
    }
)

table = Table("fault_occurrences", metadata, autoload_with=engine)

for constraint in table.foreign_key_constraints:
    print("Constraint name:", constraint.name)
    print("Columns:", list(constraint.column_keys))

engine.dispose()
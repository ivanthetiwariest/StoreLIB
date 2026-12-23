TXT PYTHON EXCEL!!!!!!!

# StoreLIB

StoreLIB is a Python library I'm making to bring spreadsheet-like databases into simple `.txt` files!

Imagine being able to create a database, add columns, edit cells, and have everything saved automatically, all using a few lines of Python. THAT'S STORELIB!

The database is stored as a table, kind of like Excel, except it's a plain text file. No complicated database systems, no SQL, just Python and TXT files!

The API is simple too! Use `createdb()` to create a database, `setcolumns()` to define its columns, `changerowcount()` to change the number of rows, and `columns[0].line[0]` to edit cells.

### Example

```python
import StoreLIB
StoreLIB.createdb("Test")
StoreLIB.setcolumns(3, "Name\nAge\nFavourite OS")
StoreLIB.changerowcount(5)

StoreLIB.columns[0].line[0] = "Ivan"
StoreLIB.columns[1].line[0] = "15"
StoreLIB.columns[2].line[0] = "ArchLinux"

StoreLIB.columns[0].line[1] = "AirGuy"  # Couldn't think up anything else
StoreLIB.columns[1].line[1] = "12"
StoreLIB.columns[2].line[1] = "Debian"

# Reload the database
StoreLIB.loaddb("Test")

print(StoreLIB.columns[0].line[0])
print(StoreLIB.columns[2].line[1])

```

And yes, there's even an `easter()` function. Because every project deserves a little fun!

## Current Issues

StoreLIB is fully functional, but there's always room for improvement!

- **Error handling:** More improvements are needed to handle unexpected file contents and saving errors.
- **Testing:** StoreLIB still needs a comprehensive test suite to catch bugs and prevent regressions.

StoreLIB already supports special-character escaping, newline support, automatic saving, dynamic column widths, row-count changes, and empty database support.

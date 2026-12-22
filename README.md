TXT PYTHON EXCEL!!!!!!!

# StoreLIB

StoreLIB is a Python library I'm making to bring spreadsheet-like databases into simple `.txt` files!

Imagine being able to create a database, add columns, edit cells, and have everything saved automatically, all using a few lines of Python. THAT'S STORELIB!

The database is stored as a table, kind of like Excel, except it's a plain text file. No complicated database systems, no SQL, just Python and TXT files!

The API is simple too! Use `createdb()` to create a database, `setcolumns()` to define its columns, `changerowcount()` to change the number of rows, and `columns[0].line[0]` to edit cells.

### Example

```python
import storelib

storelib.createdb("Students")
storelib.setcolumns(3, "Student\nRoll\nAttendance")
storelib.changerowcount(10)

storelib.columns[0].line[0] = "Ivan"
storelib.columns[1].line[0] = "01"
storelib.columns[2].line[0] = "Present"
```

And yes, there's even an `easter()` function. Because every project deserves a little fun!

## Current Issues

StoreLIB is still under development, and there's a bunch of stuff I'm working on:

- **Special characters:** Making sure `|`, quotation marks, and other characters don't break the database.
- **Newlines:** Getting line breaks to work inside cells.
- **Loading databases:** Making sure databases load correctly, even with complicated cell contents.
- **Table formatting:** Keeping the TXT files readable while supporting more types of data.
- **Column widths:** Making each column adjust to its own contents.
- **Changing row counts:** Making sure existing data survives when rows are added or removed.
- **Empty databases:** Handling databases with no rows or columns.
- **Automatic saving:** Making every cell edit save immediately.
- **Data integrity:** Making sure nothing gets lost or corrupted when saving and loading.

Update: IT'S LIVE ON PyPI! Use ```pip install StoreLIB``` and in python:
```python
import StoreLIB
```

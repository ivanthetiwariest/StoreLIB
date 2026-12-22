# StoreLIB
# A Python storage library
# Open source TXT Excel!!!
# By Ivan Tiwari :)
# Still has issues tho

# Imports
import os
import json

# Definers
database = None
columns = []
headers = []
ROW_COUNT = 5

# Here you go, the library!

# Escapes special characters
def escape(value):
    value = str(value)
    result = []

    first = len(value) - len(value.lstrip(" "))
    last = len(value.rstrip(" "))

    for i, char in enumerate(value):
        if char == "\\":
            result.append("\\\\")
        elif char == "|":
            result.append("\\|")
        elif char == "\n":
            result.append("\\n")
        elif char == "\r":
            result.append("\\r")
        elif char == "\t":
            result.append("\\t")
        elif char == " " and (i < first or i >= last):
            result.append("\\s")
        else:
            result.append(char)

    return "".join(result)


# Unescapes special characters
def unescape(value):
    result = []
    i = 0

    escapes = {
        "\\": "\\",
        "|": "|",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "s": " "
    }

    while i < len(value):
        if value[i] == "\\" and i + 1 < len(value):
            next_char = value[i + 1]

            if next_char in escapes:
                result.append(escapes[next_char])
                i += 2
                continue

        result.append(value[i])
        i += 1

    return "".join(result)


# Splits a row without breaking escaped pipes
def splitrow(line):
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("Invalid database row")

    values = []
    current = []
    escaped = False

    for char in line[1:-1]:
        if escaped:
            current.append("\\" + char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            values.append("".join(current))
            current = []
        else:
            current.append(char)

    if escaped:
        current.append("\\")

    values.append("".join(current))

    return [
        unescape(value[1:-1].rstrip(" "))
        for value in values
    ]


# Makes columns
class Column:
    def __init__(self, index):
        self.index = index
        self.data = [""] * ROW_COUNT
        self.line = self

    def __getitem__(self, index):
        return self.data[index]

    def __setitem__(self, index, value):
        self.data[index] = str(value)
        save()


# Changes the row count
def changerowcount(number):
    global ROW_COUNT

    if not isinstance(number, int) or isinstance(number, bool) or number < 0:
        raise ValueError("Invalid row count")

    ROW_COUNT = number

    for column in columns:
        column.data = (column.data + [""] * number)[:number]

    save()


# Makes a DB
def createdb(name):
    global database, columns, headers

    database = name if name.endswith(".txt") else name + ".txt"

    if os.path.exists(database):
        loaddb(database)
    else:
        columns = []
        headers = []


# Loads a DB
def loaddb(name):
    global database, columns, headers, ROW_COUNT

    database = name if name.endswith(".txt") else name + ".txt"

    if not os.path.exists(database):
        raise FileNotFoundError(database)

    content = []

    with open(database, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\r\n")

            if not line:
                continue

            if line.startswith("+") and set(line) <= {"+", "-"}:
                continue

            content.append(splitrow(line))

    if not content:
        raise ValueError("Invalid or empty database")

    headers = content[0]
    rows = content[1:]

    if not headers:
        raise ValueError("Database has no columns")

    if any(len(row) != len(headers) for row in rows):
        raise ValueError("Invalid database structure")

    ROW_COUNT = len(rows)
    columns = [Column(i) for i in range(len(headers))]

    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            columns[c].data[r] = value


# Sets column count
def setcolumns(count, definition):
    global columns, headers

    if database is None:
        raise RuntimeError("Create a database first")

    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise ValueError("Invalid column count")

    new_headers = definition.strip().splitlines()

    if len(new_headers) != count:
        raise ValueError("Column count does not match headers")

    new_columns = columns[:count]

    while len(new_columns) < count:
        new_columns.append(Column(len(new_columns)))

    for column in new_columns:
        column.data = (column.data + [""] * ROW_COUNT)[:ROW_COUNT]

    headers = new_headers
    columns = new_columns

    save()


# Saves the DB
def save():
    if database is None or not headers:
        return

    if len(columns) != len(headers):
        raise ValueError("Column structure does not match headers")

    values = [
        [escape(header) for header in headers]
    ]

    for row in range(ROW_COUNT):
        values.append([
            escape(column.data[row])
            for column in columns
        ])

    widths = [
        max(12, max(len(row[i]) for row in values))
        for i in range(len(headers))
    ]

    border = "+" + "+".join(
        "-" * (width + 2) for width in widths
    ) + "+"

    temp_database = database + ".tmp"

    try:
        with open(temp_database, "w", encoding="utf-8") as file:

            file.write(border + "\n")

            for row_index, row in enumerate(values):
                file.write(
                    "|" + "|".join(
                        " " + (
                            value.center(widths[i])
                            if row_index == 0
                            else value.ljust(widths[i])
                        ) + " "
                        for i, value in enumerate(row)
                    ) + "|\n"
                )

                file.write(border + "\n")

        os.replace(temp_database, database)

    except Exception:
        if os.path.exists(temp_database):
            os.remove(temp_database)
        raise


# DANCE DANCE REVOLUTION!!!
def easter(dancer):
    print("DANCE DANCE REVOLUTION!!!", dancer)

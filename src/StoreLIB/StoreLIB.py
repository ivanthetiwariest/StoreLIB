# StoreLIB
# A Python storage library
# Open source TXT Excel!!!
# By Ivan Tiwari :)
# Still has issues tho

# Imports
import os
import unicodedata

# Definers
database = None
columns = []
headers = []
ROW_COUNT = 5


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

    result = []

    for value in values:
        if len(value) < 2:
            raise ValueError("Invalid database cell")

        if value[0] != " " or value[-1] != " ":
            raise ValueError("Invalid database cell padding")

        result.append(unescape(value[1:-1].rstrip(" ")))

    return result


# Calculates terminal display width
def display_width(value):
    width = 0
    cluster_width = 0
    joined = False
    regional_count = 0

    for char in str(value):
        code = ord(char)
        category = unicodedata.category(char)

        if char == "\u200d":
            joined = True
            continue

        if category in ("Mn", "Me", "Cf"):
            continue

        if 0x1F3FB <= code <= 0x1F3FF:
            continue

        if code in (0xFE0E, 0xFE0F):
            continue

        char_width = (
            2 if unicodedata.east_asian_width(char) in ("F", "W")
            else 1
        )

        if 0x1F1E6 <= code <= 0x1F1FF:
            if regional_count == 0:
                cluster_width = 2
                regional_count = 1
            else:
                width += cluster_width
                cluster_width = 0
                regional_count = 0

            joined = False
            continue

        if joined:
            cluster_width = max(cluster_width, char_width)
            joined = False
            continue

        if regional_count:
            width += cluster_width
            cluster_width = 0
            regional_count = 0

        width += char_width

    width += cluster_width

    return width


# Pads text according to display width
def pad(value, width, center=False):
    value = str(value)
    spaces = max(0, width - display_width(value))

    if center:
        left = spaces // 2
        right = spaces - left

        return " " * left + value + " " * right

    return value + " " * spaces


# Makes columns
class Column:
    def __init__(self, index):
        self.index = index
        self.data = [""] * ROW_COUNT
        self.line = self

    def __getitem__(self, index):
        return self.data[index]

    def __setitem__(self, index, value):
        old_value = self.data[index]

        self.data[index] = str(value)

        try:
            save()

        except Exception:
            self.data[index] = old_value
            raise


# Changes the row count
def changerowcount(number):
    global ROW_COUNT

    if not isinstance(number, int) or isinstance(number, bool) or number < 0:
        raise ValueError("Invalid row count")

    old_count = ROW_COUNT
    old_data = [column.data[:] for column in columns]

    ROW_COUNT = number

    for column in columns:
        column.data = (column.data + [""] * number)[:number]

    try:
        save()

    except Exception:
        ROW_COUNT = old_count

        for column, data in zip(columns, old_data):
            column.data = data

        raise


# Makes a DB
def createdb(name):
    global database, columns, headers, ROW_COUNT

    new_database = name if name.endswith(".txt") else name + ".txt"

    if os.path.exists(new_database):
        loaddb(new_database)

    else:
        old_database = database
        old_columns = columns
        old_headers = headers
        old_row_count = ROW_COUNT

        database = new_database
        columns = []
        headers = []
        ROW_COUNT = 5

        try:
            save()

        except Exception:
            database = old_database
            columns = old_columns
            headers = old_headers
            ROW_COUNT = old_row_count
            raise


# Loads a DB
def loaddb(name):
    global database, columns, headers, ROW_COUNT

    new_database = name if name.endswith(".txt") else name + ".txt"

    if not os.path.exists(new_database):
        raise FileNotFoundError(new_database)

    content = []

    with open(new_database, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\r\n")

            if not line:
                continue

            if line.startswith("+") and set(line) <= {"+", "-"}:
                continue

            content.append(line)

    # Empty TXT database
    if not content:
        new_headers = []
        new_columns = []
        new_row_count = 5

    else:
        parsed = [splitrow(line) for line in content]

        new_headers = parsed[0]
        rows = parsed[1:]

        if not new_headers:
            raise ValueError("Database has no columns")

        if any(len(row) != len(new_headers) for row in rows):
            raise ValueError("Invalid database structure")

        new_row_count = len(rows)

        new_columns = [
            Column(i) for i in range(len(new_headers))
        ]

        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                new_columns[c].data[r] = value

    # Commit loaded database
    database = new_database
    headers = new_headers
    columns = new_columns
    ROW_COUNT = new_row_count


# Sets column count
def setcolumns(count, definition):
    global columns, headers

    if database is None:
        raise RuntimeError("Create a database first")

    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise ValueError("Invalid column count")

    if not isinstance(definition, str):
        raise TypeError("Column definition must be a string")

    # Preserve leading and trailing header whitespace
    new_headers = definition.splitlines()

    if len(new_headers) != count:
        raise ValueError("Column count does not match headers")

    old_columns = columns
    old_headers = headers

    new_columns = []

    for i in range(count):
        if i < len(old_columns):
            column = Column(i)
            column.data = (
                old_columns[i].data + [""] * ROW_COUNT
            )[:ROW_COUNT]

        else:
            column = Column(i)

        new_columns.append(column)

    columns = new_columns
    headers = new_headers

    try:
        save()

    except Exception:
        columns = old_columns
        headers = old_headers
        raise


# Saves the DB
def save():
    if database is None:
        return

    if len(columns) != len(headers):
        raise ValueError("Column structure does not match headers")

    if not headers:
        if columns:
            raise ValueError("Invalid empty database structure")

        # A database without columns is an empty TXT file
        temp_database = database + ".tmp"

        try:
            with open(temp_database, "w", encoding="utf-8"):
                pass

            os.replace(temp_database, database)

        except Exception:
            if os.path.exists(temp_database):
                os.remove(temp_database)

            raise

        return

    if any(len(column.data) != ROW_COUNT for column in columns):
        raise ValueError("Invalid column data length")

    values = [
        [escape(header) for header in headers]
    ]

    for row in range(ROW_COUNT):
        values.append([
            escape(column.data[row])
            for column in columns
        ])

    # Calculate individual column widths
    widths = [
        max(12, max(display_width(row[i]) for row in values))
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
                        " " + pad(
                            value,
                            widths[i],
                            center=(row_index == 0)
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

import csv

from evaloptools.ape.samples import load_table


def load_file(filename):
    with open(filename, "rt") as file_in:
        return file_in.read()


def load_pairs(path, delimiter=","):
    pairs = []
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in, delimiter=delimiter)
        for row in csvreader:
            pairs.append((row[0],row[1]))
    return pairs


def load_prompt_pairs(src_path, parameter="f1", format="csv"):
    if format == "record-legacy":
        pairs = load_pairs(src_path)
        pairs = [(filename, float(v)) for filename, v in pairs]
        return pairs
    elif format == "csv":
        table = load_table(src_path)
        keys = list(table.keys())
        keys.remove("filename")
        value = parameter
        if not parameter in keys:
            value = keys[0]
        return [(filename, float(v)) for filename, v in zip(table["filename"], table[value])]

    raise NotImplementedError(f"format: {format}")
"""
Generate test samples
"""


import csv
import os
import random

from evaloptools.ape.config import EVALS_FOLDER 

def load_table(filename):

    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        headers = next(csvreader)
        data = {key:[] for key in headers}
        for row in csvreader:
            for key, value in zip(headers,row):
                data[key].append(value)
    return data

def write_table(filename, table: dict):
    with open(filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        headers = list(table.keys())
        csvwriter.writerow(headers)
        first_key = headers[0]
        for i in range(len(table[first_key])):
            row = [table[key][i] for key in headers]
            csvwriter.writerow(row)
    


def list_sample(elements : list, indices: list):
    return [elements[i] for i in indices]

def table_sample(table: dict, indices: list) -> dict:
    """_summary_

    Args:
        table (dict): _description_
        indices (list): _description_

    Returns:
        dict: {'column1': [<data>], 'column2': [<data>], ...}
    """
    new_table = {key:list_sample(elements, indices) for key, elements in table.items()}
    return new_table


def random_sample(table : dict, size: int):
    key = list(table.keys())[0]
    indices = random.sample(range(len(table[key])), size)
    return table_sample(table, indices)


def select_by_value(table: dict, key: str, selected):
    indices = [i for i,value in enumerate(table[key]) if value == selected]
    return table_sample(table, indices)

def merge_tables(tables : list):
    headers = tables[0].keys()
    new_table = dict()
    for key in headers:
        new_table[key] = []
        for t in tables:
            new_table[key] += t[key]
    return new_table

def create_compound_sample(table: dict, key : str, selections: dict):
    """Select random samples of a table, ensuring a given quantity of each value

    Args:
        table (dict): orginal talbe
        selections (dict): value: quantity. How many of each value
    """
    samples = []
    for value, count in selections.items():
        subtable = select_by_value(table, key, value)
        sample = random_sample(subtable, count)
        samples.append(sample)
        
    merged = merge_tables(samples)
    return merged
        

def create_base_sample():
    table = load_table("data/ape/evals/full-evaluation.csv")
    new_table = dict()
    
    new_table["questionID"] = table["questionID"]
    new_table["criteria 12"] = table["criteria 8"]
    new_table["auto 12"] = [None]* len(new_table["criteria 12"])
    write_table(os.path.join(EVALS_FOLDER,"eval-crit12.csv"),new_table)

if __name__ == "__main__":
    #create_base_sample()

    #table = load_table("data/ape/examples/eval-crit12.csv")
    #sample = create_sample(table, "criteria 12", {"1":3, "2":1,"3": 1})
    #write_table("out/test/s2.csv", sample)
    table = load_table(os.path.join(EVALS_FOLDER, "full-evaluation.csv"))
    c8 = table["criteria 8"]
    for v in ["1","2","3"]:
        print(v, c8.count(v))
    pass
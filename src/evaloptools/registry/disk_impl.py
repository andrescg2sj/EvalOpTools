import json


def load_exercise(abs_path):
    with open(abs_path,"rt") as file_in:
        #return file_in.read()
        return json.load(file_in)
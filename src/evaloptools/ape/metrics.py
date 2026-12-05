

from math import sqrt
import os
import sys
from sklearn.metrics import f1_score

from evaloptools.ape.config import DFLT_RECORDS_PATH, ITERS_ROOT
from evaloptools.ape.samples import load_table

def generate_record(crit_num, parameter, out_filename = DFLT_RECORDS_PATH, iters_root=ITERS_ROOT):
    """Generate a record filename that associates a `prompt_filename` to the score that it achieves.

    Args:
        crit_num (_type_): _description_
        parameter (_type_): _description_
        out_filename (_type_, optional): _description_. Defaults to DFLT_RECORDS_PATH.
        iters_root (_type_, optional): _description_. Defaults to ITERS_ROOT.
    """
    count  = 0
    with open(out_filename, "wt") as file_out:
        # Calculate the error function (based on the `evaluation.csv` file) for each iteration.
        for filename in os.listdir(iters_root):
            folder = os.path.join(iters_root,filename)
            if os.path.isdir(folder):
                try:
                    score = extract_results(folder, crit_num, mode=parameter)
                    count += 1

                    number = filename[len("iter"):]
                    prompt_filename = f"prompt-{number}.txt"
                
                    print(f"{prompt_filename}:{score}",file=file_out)
                except:
                    print(f"failed extracting from: {filename}")
    print(f"{count} items calculated.")

def error_func(reference :list, predicted: list, mode = "basic"):
    if mode == "basic":
       return basic_errror_func(reference, predicted)
    elif mode == "quantity":
        # favour quantity
        return sum([sqrt(abs(x-y)) for x, y in zip(reference, predicted)])
    elif mode == "f1":
        return f1_score(reference, predicted, average="weighted")

    raise NotImplementedError(f"Mode: {mode}")



def calculate_params(iters_root):
    """For each subfolder, it reads the `evaluation.csv` file and calculates de error function (error_func())

    The folder given as a parameter typically contains a set of subfolders named like `iter0`, `iter1`, etc. 

    In each of these, there is:
    - an `evaluaton.csv` file.
    - a `responses` subfolders, that contains the output of the automatic reviewer. (not needed for this function).

    Args:
        iters_root (str): a path to a folder.
    """
    print(f"iteration,f1,q_error")
    for filename in os.listdir(iters_root):
        folder = os.path.join(iters_root,filename)
        if os.path.isdir(folder):
            table = load_table(os.path.join(folder, "evaluation.csv"))
            actual = [int(x) for x in table["criteria 12"]]
            pred = [int(x) for x in table["auto 12"]]
            err = error_func(actual, pred)
            f1 = f1_score(actual, pred, average="weighted")
            
            print(f"{filename},{f1},{err}")



def basic_errror_func(reference :list, actual: list):
    return sum([abs(x-y) for x, y in zip(reference, actual)])


def extract_results(iter_path, crit_num, mode="basic"):
    """Calculate the error function (given by `mode`) for an iteration.

    Args:
        iter_path (_type_): Path of the folder that contains the iteration info (fundamentally, the `evaluation.csv`).
        crit_num (_type_): number that identifies the criteria in the automatic reviewer.
        mode (str, optional): _description_. Defaults to "basic".

    Returns:
        _type_: _description_
    """
    if os.path.isdir(iter_path):
        iter_path = os.path.join(iter_path, "evaluation.csv")

    data = load_table(iter_path)
    human_eval = [int(x) for x in data[f"criteria {crit_num}"]]
    auto_eval = [int(x) for x in data[f"auto {crit_num}"]]

    score = error_func(human_eval, auto_eval, mode)
    return score


if __name__ == "__main__":

    #root = "data/ape/backups/AC-30/evals/"
    root = sys.argv[1]
    calculate_params(root)

    pass

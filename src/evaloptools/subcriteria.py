import argparse
import pandas as pd
import numpy as np
from sklearn.metrics import f1_score
from sklearn.metrics import accuracy_score


def normalize(vector: pd.Series):
    squared_module = vector.dot(vector)
    vector = vector*(1/np.sqrt(squared_module))
    return vector

def create_base(gen_vectors):
    base_vectors = []

    for gen in gen_vectors:
        vector = gen.copy()
        for axis in base_vectors:
            vector = vector - axis*axis.dot(vector)
        
        base_vectors.append(normalize(vector))
    return base_vectors


def adjust(filename, reference : str, columns : list, output = None):
    """_summary_

    Args:
        reference (str): gold_labels column name
        columns (list): subcriteria column names
    """

    df = pd.read_csv(filename)

    gen_vectors = [df[col_name] for col_name in columns]
    size = len(gen_vectors[0])
    gen_vectors.append(pd.Series([1]*size))

    base = create_base(gen_vectors)


    ref_vector = df[reference]
    
    # calculate projection
    factors = []
    projection = pd.Series([0]*size)
    for b in base:
        # prject
        factor = b.dot(ref_vector)
        factors.append(factor)
        projection += b*factor


    #round (quantify)
    prediction = projection.apply(round)

    #calculate distance
    #TODO
    assert len(ref_vector) == len(prediction), "predicted vector has unexpected length."

    #calculate prediction accuracy and F1-score
    accuracy = accuracy_score(ref_vector, prediction)
    print("  accuracy:", accuracy)
    f1 = f1_score(ref_vector, prediction, average="weighted")
    print("f1:", f1)

    if output is not None:
        df["projection"] = projection
        df["prediction"] = prediction
        df.to_csv(output)
        
    pass

def combine(correct_key, correct_distractors):
    if correct_key == 2:
        correct_key = 1

    table = [[4,1],
             [2,3],
             [3,3]]
    return table[correct_distractors][correct_key]
    

def algorithmic_prediction(filename, reference : str, corr_key_col, corr_dist_col, output = None):
    """_summary_


    Args:
        reference (str): gold_labels column name
        corr_key_col (list): subcriteria column names
        output (str): If it is not None, name of the file where the data will be written to.
    """

    df = pd.read_csv(filename)
    ref_vector = df[reference]

    corr_key_vct = df[corr_key_col]
    corr_dist_vct = df[corr_dist_col]
    size = len(corr_key_col)

    prediction = []
    for x, y in zip(corr_key_vct, corr_dist_vct):
        prediction.append(combine(x, y))

    
    #calculate distance
    #TODO
    assert len(ref_vector) == len(prediction), "predicted vector has unexpected length."

    #calculate prediction accuracy and F1-score
    accuracy = accuracy_score(ref_vector, prediction)
    print("  accuracy:", accuracy)
    f1 = f1_score(ref_vector, prediction, average="weighted")
    print("f1:", f1)

    if output is not None:
        df["prediction"] = prediction
        df.to_csv(output)
        
    pass


def mix_files(input1, input2, output, columns1, columns2):
    df1 = pd.read_csv(input1)
    df2 = pd.read_csv(input2)


    new_df = df1[columns1].copy()
    for col in columns2:
        if col in columns1:
            print(f"Warning! '{col}' was already taken from first file. Skipping.")
        new_df[col] = df2[col]

    new_df.to_csv(output)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_ad = subparsers.add_parser("adjust", help="Adjust using orthogonal projection")
    parser_ad.add_argument("input", help="Input filename (CSV).")
    parser_ad.add_argument("reference", help="gold_labels column name.")
    parser_ad.add_argument("-o", "--output", required=False, 
                           default=None, 
                            help="Output filename (CSV).")
    parser_ad.add_argument("-c","--columns",nargs="+", help="selected colummns")
    parser_sm = subparsers.add_parser("algorit", help="Perform algorighmic prediction")
    parser_sm.add_argument("input", help="Input filename (CSV).")
    parser_sm.add_argument("reference", help="gold_labels column name.")
    parser_sm.add_argument("-o", "--output", required=False, 
                           default=None, 
                           help="Output filename (CSV).")
    parser_sm.add_argument("-c","--columns",nargs=2, required = True, help="selected colummns")
    parser_mx = subparsers.add_parser("mix", help="Mix two evaluation files")
    parser_mx.add_argument("first", help="first file")
    parser_mx.add_argument("second", help="second file")
    parser_mx.add_argument("output", help="output file")
    parser_mx.add_argument("-c1","--columns1", nargs="+", help="columns form first file")
    parser_mx.add_argument("-c2","--columns2", nargs="+", help="columns form second file")


    
    args = parser.parse_args()

    if args.subcommand == "adjust":
        adjust(args.input, args.reference, columns=args.columns, output=args.output)
    elif args.subcommand == "algorit":
        algorithmic_prediction(args.input, args.reference, args.columns[0], args.columns[1], output=args.output)
    elif args.subcommand == "mix":
        mix_files(args.first,args.second, args.output, args.columns1, args.columns2)

        

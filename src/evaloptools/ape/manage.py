import argparse
import filecmp
import os
import shutil
import pandas as pd
from evaloptools.ape.config import BACKUPS_FOLDER, ITERS_ROOT, MODEL_LABELS, SAMPLE_DIST
from evaloptools.ape.main import EVALUATOR_PATH, benchmark_prompt, create_iteration_environment, load_file, load_pairs, OPTIMIZATION_RUNS_FOLDER, DFLT_RECORDS_PATH, truncate_record, update_criteria
from evaloptools.ape.metrics import extract_results, generate_record
from evaloptools.ape.util import load_prompt_pairs
from evaloptools.generation.llmgen import MODELS_PATH
from evaloptools.utils.utils import gen_timestamp

DEFAULT_FULL_DISTRIBUTION = 180

#select prompts
def select_best_pairs(pairs, count : int,greater_better=False):
    """Select best prompts

    Args:
        count (int): number of prompts to get
        src_path (_type_): path to record.csv
    """
    #pairs = load_prompt_pairs(src_path)
    pairs_copy = pairs.copy()
    pairs_copy.sort(key=lambda p:p[1])
    if greater_better:
       pairs_copy.reverse() 
    return pairs_copy[:count]

def stats(src_path=DFLT_RECORDS_PATH,parameter="f1",greater_is_better=False,show=20, format="csv"):
    pairs = load_prompt_pairs(src_path, parameter=parameter,format=format)
    
    values = [p[1] for p in pairs]
    for i in range(int(max(values))):
        n = values.count(i)
        print(f"{i}: {n} occurrenced")
    pass

    sel = select_best_pairs(pairs, show,greater_better=greater_is_better)
    for i, (f, s) in enumerate(sel):
        print(f"{i}:{f} {s}")



def copy_selection(file_score_pairs: list, src_path, dst_path, output = None):
    if output is not None:
        file_out = open(output, "wt")
    for i, (filename, score) in enumerate(file_score_pairs):
        from_path = os.path.join(src_path, filename)
        to_path = os.path.join(dst_path, f"prompt-{i}.txt")
        shutil.copy(from_path, to_path)
        if output is not None:
            print(f"{i}: {from_path} -> {to_path} ({score})", file=file_out)

    if output is not None:
        file_out.close()



def get_best_prompt_filenames(ratings_filename, count: int, parameter="f1") -> tuple[str,float]:
    """_summary_

    Args:
        ratings_filename (_type_): _description_
        count (int): _description_
        parameter (str, optional): _description_. Defaults to "f1".

    Returns:
        tuple[str,number]: filename,score pairs
    """
    if parameter in ["q_error", "b_error"]:
        pairs = load_prompt_pairs(ratings_filename)
        return select_best_pairs(pairs,count)
    elif parameter == "f1":
        ratings_df = pd.read_csv(ratings_filename)
        sorted_df = ratings_df.sort_values(by=["f1"],ascending=False)
        filenames = list(sorted_df["filename"].values[:count])
        scores = list(sorted_df["f1"].values[:count])
        return [(name,score) for name,score in zip(filenames,scores)]

def record_to_metrics(in_filename, out_filename, parameter="f1"):
    file_score_pairs = load_pairs(in_filename)
    with open(out_filename, "wt") as file_out:
        print(f"filename,{parameter}",file=file_out)
        for filename, score in file_score_pairs:
            print(f"{filename},{score}",file=file_out)



def copy_best_prompts(src_path, dst_path, count : int,  
                      ratings_filename = None, parameter="f1", 
                      report_filename = None):
    
    if ratings_filename is None:
        if parameter == "f1":
            raise NotImplementedError("No default ratings filename for 'f1' parameter.")
        ratings_filename = os.path.join(src_path,"record.csv")
    file_score_pairs = get_best_prompt_filenames(ratings_filename,count=count,parameter=parameter)
    #filenames = [filename for filename, _ in file_score_pairs]
    copy_selection(file_score_pairs, src_path, dst_path, output=report_filename)
    return file_score_pairs




def backup_data(subfolder = None):
    if subfolder is None:
        subfolder = gen_timestamp()
        #create backup folder
    target_folder = os.path.join(BACKUPS_FOLDER, subfolder)
    os.makedirs(target_folder, exist_ok=True)

    #save prompts, records (data/ape/runs)
    #for filename in os.listdir(OPTIMIZATION_RUNS_FOLDER):
    #    shutil.copy(os.path.join(OPTIMIZATION_RUNS_FOLDER,filename), target_folder)
    shutil.copytree(OPTIMIZATION_RUNS_FOLDER, os.path.join(target_folder,"runs"))

    # save iterations (from benchmark)
    ape_path = os.path.join(EVALUATOR_PATH, "data/model_labels/ape")
    shutil.copytree(ape_path, os.path.join(target_folder, "evals"))
    return target_folder


def clear_folder(folder):
    #Ref: https://stackoverflow.com/questions/185936/how-to-delete-the-contents-of-a-folder#185941
    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print('Failed to delete %s. Reason: %s' % (file_path, e))


def clear_iterations():

    ape_path = os.path.join(EVALUATOR_PATH, "data/model_labels/ape")
    clear_folder(ape_path)
    pass


def reset_base():
    truncate_record()

    filenames = list(os.listdir(OPTIMIZATION_RUNS_FOLDER))
    filenames.remove("prompt-0.txt")
    for filename in filenames:
        if filename.endswith(".txt"):
            os.remove(os.path.join(OPTIMIZATION_RUNS_FOLDER, filename))
    

def compare_prompts(src_folder, dst_folder):
    """Find out which prompts form dst_folder came from src_folder.

    Args:
        src_path (_type_): _description_
        dst_path (_type_): _description_
    """
    pairs = load_prompt_pairs(os.path.join(src_folder,"record.csv"))
    pairs_copy = pairs.copy()
    pairs_copy.sort(key=lambda p:p[1])
    
    for i, (filename, score) in enumerate(pairs_copy):
        
        
        dst_filename = f"prompt-{i}.txt"
        src_fullpath = os.path.join(src_folder, filename)
        dst_fullpath = os.path.join(dst_folder, dst_filename)
        if not os.path.exists(dst_fullpath):
            break
        equal = filecmp.cmp(src_fullpath, dst_fullpath, shallow=False)
        if equal:
            print(f"{filename} ({score}) -> {dst_filename}.")
        else:
            print(f"{src_fullpath} ({score}), {dst_fullpath} are different.")
            #break

    

def write_selection(src_path, dst_path, file_score_pairs: tuple[str,float]):
    
    with open(os.path.join(dst_path, "selection.txt"),"wt") as file_out:
        print(f"src: {src_path}", file=file_out)
        print(f"dst: {dst_path}", file=file_out)
        print("files:")
        for filename, score in file_score_pairs:
            print(filename, file=file_out)



def backup_clear_select(subfolder = None, number = 20, parameter="f1"):
    backup_folder = backup_data(subfolder)

    #clear
    clear_folder(OPTIMIZATION_RUNS_FOLDER)
    clear_iterations()

    #TODO: record to metrics
    #ratings = os.path.join(backup_folder, "metrics.csv")
    #record_to_metrics(os.path.join(backup_folder,"runs","record.csv"), 
    #                  ratings)
    ratings = os.path.join(backup_folder,"runs","record.csv")
    #select
    report_filename = os.path.join(OPTIMIZATION_RUNS_FOLDER, "selection.txt")
    file_score_pairs = copy_best_prompts(os.path.join(backup_folder, "runs"), OPTIMIZATION_RUNS_FOLDER, number,
                                        ratings_filename=ratings, 
                                        parameter=parameter,
                                        report_filename=report_filename)


def check_iter_path(iter_path):
    """Check iteration path
    
    If it is relative, return an absolute path, inside MODELS_PATH
    If it is absolute, check that it is already inside MODELS_PATH

    Args:
        iter_path (_type_): _description_

    Returns:
        _type_: _description_
    """

    abs_path = os.path.abspath(iter_path)
    if iter_path != abs_path:
        if iter_path.startswith(MODELS_PATH):
            return iter_path
        return None
    return abs_path
    

def single_process(prompt_path, iter_path, crit_num, parameter = "quantity", distribution: dict = SAMPLE_DIST):
        """Calculate performance (parameter) for a given prompt.

        (See: main.process())
        """
        iter_path = check_iter_path(iter_path)
        if iter_path is None:
            print(f"Iteration path should be relative or inside {MODEL_LABELS}")
            return


        #Load prompt
        prompt = load_file(prompt_path)

        update_criteria(crit_num, prompt)


        if not os.path.exists(iter_path):
            os.makedirs(iter_path, exist_ok=True)

        create_iteration_environment(iter_path, crit_num,
                                                 distribution=distribution)


        #print("TEST")
        #score = 0
        score = benchmark_prompt(iter_path, crit_num, parameter=parameter)

        #register_prompt(prompt_path, score, parameter=parameter)

        print(prompt_path, " -> score:", score)
        return score



if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(prog='manage')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_slc = subparsers.add_parser('select', help='copy best prompts')
    parser_slc.add_argument("src", help="Source path that contains all the prompts.")
    parser_slc.add_argument("dst", default=OPTIMIZATION_RUNS_FOLDER , help="destination path")
    parser_slc.add_argument("-n", "--number", type=int, default=20, help="number of prompts to select")
    parser_slc.add_argument("-p", "--parameter", default="f1")
    parser_slc.add_argument("-r", "--ratings", help="file that contains prompt ratings")
    parser_slc.add_argument("-w", "--write", action="store_true", help="write selected filenames")

    parser_stt = subparsers.add_parser('stats', help='Show statistics')
    parser_stt.add_argument("-f", "--file", default=DFLT_RECORDS_PATH) 
    parser_stt.add_argument("-g", "--greater", action="store_true") 
    parser_stt.add_argument("-p", "--parameter", default="f1") 
    parser_stt.add_argument("-s", "--show", type=int, default=20, 
                            help="Number of items to show") 
    parser_rst = subparsers.add_parser('reset', help='reset training')
    parser_rst.add_argument("mode", choices=["base","clear","record","iters"], default="base")
    parser_bkp = subparsers.add_parser('backup', help='create a backup of existing data')
    parser_bkp.add_argument('-s','--subfolder', help='target backup subfolder')
    parser_cmp = subparsers.add_parser('compare', help='compare files in folders, to track prompt generation')
    parser_cmp.add_argument("src", help="source path")
    parser_cmp.add_argument("dst", help="destination path")
    parser_rcd = subparsers.add_parser('record')
    parser_rcd.add_argument("iterpath", help="Iterations root path.")
    parser_rcd.add_argument("output", help="Output file path.")
    parser_crt = subparsers.add_parser('update', help='Update benchmark criteria with a given prompt.')
    parser_crt.add_argument('path', help='Prompt file path')
    parser_crt.add_argument('-c', "--criteria", type=int, default=12, help='criteria number')
    parser_scr = subparsers.add_parser('score', help='Get the score for a given evaluation file.')
    parser_scr.add_argument('path', help='Evaluation file path')
    parser_scr.add_argument('-c', "--criteria", type=int, default=12, help='criteria number')
    parser_scr.add_argument('-p', "--parameter",  default="f1", help='Parameter to be evaluated.')
    parser_mt = subparsers.add_parser('metrics', help='Create new metrics file')
    parser_mt.add_argument("record", help="record (input) filename")
    parser_mt.add_argument("metrics", help="metrics (output) filename")

    parser_bcs = subparsers.add_parser('buclse', help='Backup clear and select')
    parser_bcs.add_argument('-s','--subfolder', help='target backup subfolder')
    parser_bcs.add_argument("-n", "--number", type=int, default=20, help="number of prompts to select")
    parser_ppe = subparsers.add_parser('prompteval', help='Evaluate a single prompt')
    parser_ppe.add_argument('promptfile', help='Filename that contains the prompt')
    parser_ppe.add_argument('dst', help='Destination path where the calculations will be stored.')
    parser_ppe.add_argument('-p', "--parameter",  default="f1", help='Parameter to be evaluated.')
    parser_ppe.add_argument('-c', "--criteria", type=int, default=101, help='criteria number')



    args = parser.parse_args()
    
    if args.subcommand == "select":
        ratings = args.ratings
        if ratings is None:
            ratings = os.path.join(args.src, "record.csv")
        if args.write:
            report_filename = os.path.join(args.dst, "selection.txt")
        file_score_pairs = copy_best_prompts(args.src, args.dst, args.number,
                                             ratings_filename=ratings, 
                                             parameter=args.parameter,report_filename=report_filename)

    elif args.subcommand == "stats":
        stats(args.file,args.parameter, greater_is_better=args.greater, show=args.show)
    elif args.subcommand == "reset":
        if args.mode == "base":
            reset_base()
        elif args.mode == "record":
            os.remove(DFLT_RECORDS_PATH)
            print("Removed:", DFLT_RECORDS_PATH)
        elif args.mode == "iters":
            clear_iterations()
        elif args.mode == "clear":
            clear_folder(OPTIMIZATION_RUNS_FOLDER)
            clear_iterations()
    

    elif args.subcommand == "backup":
        backup_data(args.subfolder)


    elif args.subcommand == "compare":
        compare_prompts(args.src,args.dst)

    elif args.subcommand == "record":
        generate_record(12, "f1", out_filename=args.output,iters_root= args.iterpath)

    elif args.subcommand == "update":
        prompt = load_file(args.path)
        update_criteria(args.criteria, prompt)

    elif args.subcommand == "score":
        score = extract_results(args.path,args.criteria,args.parameter)
        print("score:",score)
    elif args.subcommand == "metrics":
        record_to_metrics(args.record, args.metrics)
    elif args.subcommand == "buclse":
        backup_clear_select(args.subfolder,args.number)
    elif args.subcommand == "prompteval":
    
        single_process(args.promptfile, args.dst, crit_num=args.criteria, parameter=args.parameter, 
                       distribution=DEFAULT_FULL_DISTRIBUTION)
        #(prompt_path, iter_path, crit_num, parameter = "quantity", distribution: dict = SAMPLE_DIST):


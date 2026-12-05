
#TODO: Unify load_table() / load_pairs()

import argparse
import json
import os
import subprocess


from evaloptools.ape.util import load_prompt_pairs
from evaloptools.ape.metrics import extract_results
from evaloptools.ape.samples import create_compound_sample, load_table, random_sample, write_table
from evaloptools.ape.config import DFLT_RECORDS_PATH, END_LINE, EVALUATOR_PATH, ITERS_ROOT, META_PROMPT_TEMPLATE, OPTIMIZATION_RUNS_FOLDER, PGEN_CONFIG, PROMPTS_PATH, RECORDS_FILENAME, SAMPLE_DIST, SYSTEM_PROMPT
from evaloptools.ape.util import load_file, load_pairs
from evaloptools.generation.chatbot import GenericChatBot
from evaloptools.generation.extchatbots import StubChatBot
from evaloptools.generation.oaichatbot import OpenAIChatBot, StoredOAIChatBot


from datetime import datetime
import evaloptools.llm.gptr_config




DEFAULT_TARGET_SCORE = 1

# Modelo caro: gpt-4-0613

#SELECTED_MODEL = "gpt-4o-mini-2024-07-18"
#SELECTED_MODEL = "gpt-5.4-pro-2026-03-05" ## Not a chat model?
SELECTED_MODEL = "gpt-5.4-2026-03-05"

class TokenCounter:

    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
    
    def update(self, input, output):
        self.total_input_tokens += input
        self.total_output_tokens += output

counter = TokenCounter()

def write_file(filename, text):
    with open(filename, "wt") as file_out:
        file_out.write(text)


def generate_question_file(path, prompt):
    base = load_file("data/ape/base/question_base.txt")
    #write_file(os.path.join("principle_{crit_num}"), principle_text)
    question_text = prompt
    write_file(path, base + question_text)

def update_criteria(crit_num : int, prompt : str):
    """Updates the question file with the given prompt.

    It requires an existing folder for the given criteria number (crit_num) 
    with the principle and system prompt.

    Args:
        crit_num (int): criteria number.
        prompt (str): prompt text.
    """

    #principle_text = "" #TODO

    path = os.path.join(PROMPTS_PATH, f"criteria_{crit_num}")

    generate_question_file(os.path.join(path, f"question_{crit_num}.txt"), 
                           prompt)


def target_path(iter_num):
    iter_path = os.path.join(ITERS_ROOT, f"iter{iter_num}")
    return iter_path


def create_sample_as_file(src_path, target_filename, 
                          distribution : int | dict, key = None):
    """Create a sample of an `evaluation.csv`-type table.
    """
    table = load_table(src_path)
    if type(distribution) == int:
        sample = random_sample(table, distribution)
    elif type(distribution) == dict:
        sample = create_compound_sample(table, key, distribution)
    write_table(target_filename, sample)



def create_iter_path(iter_num):
    iter_path = target_path(iter_num)

    if not os.path.exists(iter_path):
        os.makedirs(iter_path,exist_ok=True)
    print("folder created:", iter_path)


def create_iteration_environment(iter_path, crit_num,
                                 distribution : int | dict  = SAMPLE_DIST):

    
    #prepare evaluations.csv
    #Obs: this requires iter_path to be an absolute path. Otherwise, 
    # evaluation.csv will not be available for the benchmark.
    target_filename = os.path.join(iter_path, "evaluation.csv") 
    if os.path.exists(target_filename):
        print("Warning: rewiriting:", target_filename)
        os.remove(target_filename)
    
    src_path = f"data/ape/evals/eval-crit{crit_num}.csv"
    create_sample_as_file(src_path, target_filename, 
                          distribution, key = f"criteria {crit_num}")
    #shutil.copy(EVALUATIONS_SAMPLE, target_filename)


def run_benchmark(iter_path, crit_num):

    #command = 'python src/main.py models.model_gpt {iter_path} --mcqs data/mcqs/round3/   --criteria "({crit_num})"'

    subprocess.run(["scripts/benchmark.sh", iter_path, str(crit_num)])

    #IDEA: sería bueno no perder interactividad, o hacer seguimiento de cómo va el proceso, si responde, si se estrella... e.g. ¿capturar la salida por consola?


def load_previous_prompts(folder=OPTIMIZATION_RUNS_FOLDER, filename=RECORDS_FILENAME):


    prompts = []
    record_path = os.path.join(folder, filename)
    if not os.path.exists(record_path):
        return prompts
    #pairs = load_pairs(record_path)
    pairs = load_prompt_pairs(record_path)
    for prompt_filename, score in pairs:
        prompt = load_file(os.path.join(folder, prompt_filename))
        prompts.append({"prompt": prompt, "score": score})
    return prompts

def register_prompt(prompt_path, score, path=DFLT_RECORDS_PATH, 
                    parameter="f1",
                    score_fmt=None, delimiter=","):
    location, filename = os.path.split(prompt_path)
    add_header = not os.path.exists(path)
    with open(path, "at") as file_out:
        if add_header:
            file_out.write(delimiter.join(["filename",parameter])+ END_LINE)

        if score_fmt is None:
            s_score = str(score)
        else:
            s_score = score_fmt.format(score)
        file_out.write(delimiter.join([filename, s_score])+ END_LINE)



def next_prompt(iter_num):
    prompt_path = get_prompt_path(iter_num)
    if os.path.exists(prompt_path):
        return load_file(prompt_path)
    optimize_prompt(iter_num)

def generate_meta_prompt(iter_num, mode : str, 
                         config : dict):
    previous_attempts = ""
    prompts = load_previous_prompts()


    if len(prompts) > 0:

        previous_attempts = """A continuación se muestra una lista de prompts, cada uno junto con la puntuación (score) que le corresponde en un banco de pruebas.

    """
        for item in prompts:
            previous_attempts += json.dumps(item) + END_LINE

    mod_index = iter_num % len(config["modifiers"])
    modifiers = config["modifiers"][mod_index]
    
    target = {"minimize":"menor","maximize":"mayor"}[mode]
    meta_prompt = META_PROMPT_TEMPLATE.format(topic=config["topic"],
                                              target=target,
                                              modifiers=modifiers,
                                              previous_attempts=previous_attempts)
    
    return meta_prompt


def optimize_prompt(iter_num, config, mode = "minimize", 
                    chatbot : GenericChatBot  = None):
    #DATA:
    # list of prompts and error values.
    # meta-prompts
    # e.g. distinto a los anteriores, más laxo, permisivo, ... que no se fije tanto en la diferencia
    # creativo, aleatorio
    # se refiere a la diferencia entre opciones.
    # 

    meta_prompt = generate_meta_prompt(iter_num, mode, config=config)

    if chatbot is None:
        #chatbot = OpenAIChatBot(system_role=system_role)
        chatbot = StoredOAIChatBot(system_role=SYSTEM_PROMPT,model=SELECTED_MODEL)
        #chatbot = StubChatBot()
    else:
        chatbot.restart()
   
    new_prompt = chatbot.bu_ask("new-prompt", meta_prompt)
    input, output = chatbot.token_usage()
    counter.update(input, output)
    #total_input_tokens += input
    #total_output_tokens += output

    return new_prompt


def benchmark_prompt(iter_path, crit_num, parameter="quantity"):

    run_benchmark(iter_path, crit_num)
    score = extract_results(iter_path, crit_num,mode=parameter)

    return score

def test_process(prompt, prompt_path, iter_num, crit_num, parameter = "quantity", distribution: dict = SAMPLE_DIST):
        update_criteria(crit_num, prompt)
        iter_path = create_iter_path(iter_num)
        create_iteration_environment(iter_path, crit_num,
                                                 distribution=distribution)
        score = benchmark_prompt(iter_path, crit_num, parameter=parameter)
        register_prompt(prompt_path, score, parameter=parameter)

        print(prompt_path, " -> score:", score)
        return score


    

def process(prompt, prompt_path, iter_num, crit_num, parameter = "quantity", distribution: dict = SAMPLE_DIST):
        """Calculate performance (parameter) for a given prompt.
        """
        update_criteria(crit_num, prompt)
        iter_path = create_iter_path(iter_num)
        create_iteration_environment(iter_path, crit_num,
                                                 distribution=distribution)
        score = benchmark_prompt(iter_path, crit_num, parameter=parameter)
        register_prompt(prompt_path, score, parameter=parameter)

        print(prompt_path, " -> score:", score)
        return score


def get_prompt_path(iter_num):
        out_filename = f"prompt-{iter_num}.txt"
        return os.path.join(OPTIMIZATION_RUNS_FOLDER, out_filename)



def run_step(iter_num, crit_num):
        new_prompt = next_prompt(iter_num)

        prompt_path = get_prompt_path(iter_num)
        write_file(prompt_path, new_prompt)
        print("Prompt stored at:", prompt_path)

        process(new_prompt, prompt_path, iter_num, crit_num)


def run_again(iter_num, crit_num):
        prompt_path = get_prompt_path(iter_num)
        prompt = load_file(prompt_path)

        truncate_record(iter_num)
        
        process(prompt, prompt_path, iter_num, crit_num)


BY_NUMBER = "by-number"
TARGET_SCORE = "target-score"
NO_GENERATION = "no-generation"

def write_log(iter_num, model,  dist, other : str = ""):
    log_filepath = os.path.join(OPTIMIZATION_RUNS_FOLDER, "generation.log")
    with open(log_filepath, "at") as file_out:
        print(f"Start: {datetime.now().isoformat()}",file=file_out)
        print(f"- Iteration: {iter_num}",file=file_out)
        print(f"- Model: {model}",file=file_out)
        print(f"- sample distribution: {dist}",file=file_out)
        if other != "":
            print(f"- other info: {other}",file=file_out)


def main(target_score = DEFAULT_TARGET_SCORE,restart=False, 
         stop_mode=TARGET_SCORE, 
         iter_limit=1, optimization="minimize"):
    crit_num = 12

    if restart:
        iter_num = 0
    else:
        prompts = load_previous_prompts()
        iter_num = len(prompts)

    write_log(iter_num, SELECTED_MODEL, SAMPLE_DIST)    

    score = abs(DEFAULT_TARGET_SCORE) * 2


    chatbot = StoredOAIChatBot(system_role=SYSTEM_PROMPT,model=SELECTED_MODEL)

    while score > target_score:
        prompt_path = get_prompt_path(iter_num)
        if os.path.exists(prompt_path):
            prompt = load_file(prompt_path)
        else:
            if stop_mode == NO_GENERATION:
                print("No existing prompts available. Stop.")
                break
            prompt = optimize_prompt(iter_num, chatbot=chatbot)
            write_file(prompt_path, prompt)
            print("New prompt written:", prompt_path)
        print("input tokens (total):", counter.total_input_tokens)
        print("output tokens (total):", counter.total_output_tokens)
        
        process(prompt, prompt_path, iter_num, crit_num)
        iter_num += 1
        if stop_mode == BY_NUMBER and iter_num >= iter_limit:
            break
    print("Finished.")

def truncate_record(num_records = 1):
    # Re-write records, leave base case only
    record = load_file(DFLT_RECORDS_PATH)
    lines = record.splitlines()
    write_file(DFLT_RECORDS_PATH, END_LINE.join(lines[:num_records])+END_LINE)

def update_records(crit_num, parameter="quantity"):
    #pairs = load_pairs(DFLT_RECORDS_PATH)
    iter_num = 0
    prompt_path = get_prompt_path(iter_num)

    os.remove(DFLT_RECORDS_PATH)

    while os.path.exists(prompt_path):
        iter_path = target_path(iter_num)
        score = extract_results(iter_path,crit_num,mode=parameter)

        register_prompt(prompt_path, score, parameter=parameter, score_fmt="{:.3f}")
        
        iter_num += 1
        prompt_path = get_prompt_path(iter_num)


def test_meta_prompt(mode = "minimize"):

    prompts = load_previous_prompts()
    iter_num = len(prompts)

    mp = generate_meta_prompt(iter_num, mode)
    print(mp)



if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(prog='benchmark-ape')
    parser.add_argument("-c", "--chatbot",choices=["openai", "stub"],default="openai")
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_run = subparsers.add_parser('run', help='run optimization')
    parser_run.add_argument("-r", "--restart",action="store_true")
    parser_run.add_argument("-s", "--stopmode",choices=[BY_NUMBER,TARGET_SCORE, NO_GENERATION], default=TARGET_SCORE)
    parser_run.add_argument("-l", "--limit",type=int, default=1)
    parser_step = subparsers.add_parser('step', help='run one step of optimization')
    parser_step.add_argument("-n","--number", type=int)
    parser_rcd = subparsers.add_parser('record')

    parser_tst = subparsers.add_parser('test')
    parser_tst.add_argument("item")

    crit_num = 12

    args = parser.parse_args()
    if args.subcommand == "run":
        if args.limit > 1:
            args.stopmode = BY_NUMBER
        if args.stopmode == BY_NUMBER:
            print("limit:", args.limit)
        main(restart=args.restart, stop_mode=args.stopmode, iter_limit=args.limit)

    if args.subcommand == "step":
        if args.number is None:
            prompts = load_previous_prompts()
            iter_num = len(prompts)
        
            run_step(iter_num, crit_num)
        else:
            iter_num = args.number
            print("Running again:", iter_num)
            run_again(iter_num, crit_num)
    elif args.subcommand == "test":
        if args.item == "metaprompt":
            test_meta_prompt()
            pass
    elif args.subcommand == "record":
        update_records(crit_num)


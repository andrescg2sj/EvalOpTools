



import csv
import json
import os
from evaloptools.expt.analyze import BASE_PATH, print_to_string
from evaloptools.generation.extchatbots import AutoStoreChatBot, StubChatBot
from evaloptools.postproc.reformat import EXC_PREFIX, exercise_to_Ramesh_et_al_2024, qID_from_excrp
from evaloptools.registry.disk_impl import load_exercise
from evaloptools.utils.text.basic import load_list


LABELS = os.path.expanduser("~/phd-prj/external/mcq-llm-autoeval/data/model_labels/gpt-o4m-round3-tst1/evaluation.csv")

def load_text(filename):
    with open(filename, "rt") as file_in:
        return file_in.read()

PROMPT_VERSION = "v4"

VERSION_PATH = f"data/prompts/{PROMPT_VERSION}"

#TODO: load from data/prompts/.../improver_system_prompt.txt
IMPROVER_SYSTEM_PROMPT = load_text(os.path.join(VERSION_PATH,"improver_system_prompt.txt"))


IMPROVER_BRIEFING_PROMPT = load_text(os.path.join(VERSION_PATH,"briefing.txt"))


TASK1_TEMPLATE = load_text(os.path.join(VERSION_PATH,"task1_template.txt"))

TASK2_PROMPT = load_text(os.path.join(VERSION_PATH,"task2_prompt.txt"))

def read_columns(filename, columns : list[str]):
    
    data = {k: [] for k in columns}
    with open(filename, "rt") as file_in:
        csvreader = csv.DictReader(file_in)
        for row in csvreader:
            for k in columns:
                data[k].append(row[k])
    return data


def reshape(data : dict, key: str, columns: list[str]):
    new_data = {k: [] for k in data[key]}
    for col in columns:
        for k, v in zip(data[key], data[col]):
            new_data[k].append(v)
    
    return new_data



def build_sample(exercise_refs : list):
    """Build a text 

    Args:
        exercises (list): list of references to exercises 
    
    Returns:
        the string with the sample that includes all exercises
    """

    sample_texts = []


    reviews = read_columns(LABELS, ["questionID","criteria 8", "auto 8"])
    
    rev_dict = reshape(reviews, "questionID", ["criteria 8", "auto 8"])

    for reference in exercise_refs:
        # load exercises from list
        full_path = os.path.join(BASE_PATH, reference)
        exercise = load_exercise(full_path)    

        # convert to Ramesh format (see SYSTEM_PROMPT).
        rms_exercise = exercise_to_Ramesh_et_al_2024(exercise)

        # añadir identificador
        qid = qID_from_excrp(reference)
        rms_exercise["identifier"] = qid
        rms_exercise["criteria 8"] = rev_dict[qid][0]
        rms_exercise["auto 8"] = rev_dict[qid][0]

        str_exc = print_to_string(json.dumps(rms_exercise, indent=4))
        sample_texts.append(str_exc)
        pass

    sample = "\n\n".join(sample_texts)
    return sample
    pass


def execute():

    #build sample
    exercise_refs = find_exercises()
    print(f"{len(exercise_refs)} exercises found")
    sample = build_sample(exercise_refs)

    output_filename = f"out/improved-prompt-{PROMPT_VERSION}.txt"
    if os.path.exists(output_filename):
        print("file already exists: ", output_filename)
        print("Exiting...")
        return

    
    chatbot = AutoStoreChatBot(system_role=IMPROVER_SYSTEM_PROMPT)
    chatbot.set_model("gpt-4o-mini-2024-07-18")
    #chatbot = StubChatBot()

    ar_prompt_path = os.path.expanduser("~/phd-prj/external/mcq-llm-autoeval/config/prompts/criteria_8/principle_8.txt")
    autorev_prompt = load_text(ar_prompt_path)
    print("Briefing...")
    bf_answer = chatbot.bu_ask("briefing", IMPROVER_BRIEFING_PROMPT)
    print(bf_answer)
    print("Task 1...")
    task1_prompt = TASK1_TEMPLATE.format(mcq_samples=sample, autorev_prompt=autorev_prompt)
    task1_answer = chatbot.bu_ask("task1", task1_prompt)
    print(task1_answer)
    # rest of tasks:
    task_files = find_task_files()
    for n, task in enumerate(task_files,2):
        print(f"Task {n}:", task)
        task_prompt = load_text(os.path.join(VERSION_PATH, task))
        task_answer = chatbot.bu_ask(f"task{n}", task_prompt)
        print(task_answer)
    
    #write last answer
    with open(output_filename, "wt") as file_out:
        file_out.write(task_answer)


def find_exercises():
    path = os.path.join(BASE_PATH, EXC_PREFIX)
    return [os.path.join(EXC_PREFIX, filename) for filename in os.listdir(path) if filename.endswith(".json")]

def find_task_files(path = VERSION_PATH):
    files = os.listdir(path)
    task_files = [filename for filename in files if filename.startswith("task")]
    task_files.sort()
    while task_files[0].startswith("task1"):
        task_files.pop(0)
    return task_files


    



def test_find_task_files():
    print(find_task_files())



if __name__ == "__main__":

    exercise_refs = find_exercises()
    execute()

    #print("exercises:", len(exercise_refs))
    #test_find_task_files()
    pass

#TODO: 
#
# - ¿Estarán escapados los saltos de línea en el JSON? ¿Deben estarlo?
#
#

import argparse
import json
import io
import os

import evaloptools.llm.gptr_config

from evaloptools.pipeline.pipeline import AutoStoreChatBot
#from evaloptools.generation.chatbot import StubChatBot
from evaloptools.postproc.reformat import exercise_to_Ramesh_et_al_2024, qID_from_excrp
from evaloptools.registry.disk_impl import load_exercise
from evaloptools.utils.text.basic import load_list



#Inspirado en Ramesh et al., 2024 (tomado del criterio 6, modificado)
ANALYZER_SYSTEM_PROMPT = """
Eres un asistente de ingeniería del aprendizaje enfocado en evaluar la calidad de preguntas de opción múltiple.

Una pregunta de opción múltiple es un conjunto de tres componentes diseñados para evaluar la comprensión que un estudiante tiene sobre un determinado tema, dado un contexto particular de lo que se espera que el estudiante sepa. Los tres componentes de una pregunta de opción múltiple son los siguientes: el enunciado (Stem), la respuesta correcta y dos distractores. Siempre debe haber una sola respuesta correcta y dos distractores.

Las preguntas de opción múltiple se proporcionarán en formato JSON, como se muestra a continuación.
{
    "question": "<QUESTION_TEXT>",
    "identifier": "<CODE>",
    "choices": [
        {
            "choice": "<CHOICE_TEXT>",
            "correct": <TRUE/FALSE>,
            "feedback": "<FEEDBACK_TEXT>"
        },
        {
            "choice": "<CHOICE_TEXT>",
            "correct": <TRUE/FALSE>,
            "feedback": "<FEEDBACK_TEXT>"
        },
        {
            "choice": "<CHOICE_TEXT>",
            "correct": <TRUE/FALSE>,
            "feedback": "<FEEDBACK_TEXT>"
        }
    ]
}
"""

PROMPT_ONE_FEATURE = """
Considera la lista de ejercicios ofrecidos a continuación en en formato JSON.
Indica una característica que este conjunto de ejercicios tiene un común.

{sample}
"""

PROMPT_N_FEATURES = """
Considera la lista de ejercicios ofrecidos a continuación en en formato JSON.
Devuelve una lista de {number} característica que este conjunto de ejercicios tiene un común.

{sample}
"""


PROMPT_SUBGROUPS = """
Considera la lista de ejercicios ofrecidos a continuación en en formato JSON.
Agrupa los ejercicios por similaridad. No hagas menos de 3 grupos ni más de 5.

Para describir los grupos, indica la lista de identificadores que lo conforman, junto con una descripción 
breve de la característica define dicho grupo. Recuerda que el identificador de cada ejercicio es el contenido
del campo 'identifier' incluído en la estructura JSON.

{sample}
"""

BASE_PATH = os.path.expanduser("~/phd-prj/labeler/trunk/data/exercises/")


#Ref: https://stackoverflow.com/questions/39823303/python3-print-to-string#39823534
def print_to_string(*args, **kwargs):
    output = io.StringIO()
    print(*args, file=output, **kwargs)
    contents = output.getvalue()
    output.close()
    return contents



def build_sample(exercise_refs : list):
    """Build a text 

    Args:
        exercises (list): list of references to exercises 
    
    Returns:
        the string with the sample that includes all exercises
    """

    sample_texts = []

    for reference in exercise_refs:
        # load exercises from list
        full_path = os.path.join(BASE_PATH, reference)
        exercise = load_exercise(full_path)    

        # convert to Ramesh format (see SYSTEM_PROMPT).
        rms_exercise = exercise_to_Ramesh_et_al_2024(exercise)

        # añadir identificador
        rms_exercise["identifier"] = qID_from_excrp(reference)

        str_exc = print_to_string(json.dumps(rms_exercise, indent=4))
        sample_texts.append(str_exc)
        pass

    sample = "\n\n".join(sample_texts)
    return sample
    pass
    

def build_feature_prompt(sample, number):
    """_summary_

    Args:
        sample (str): exercises sample
        number (int): number of features to extract
    """
    if args.number == 1:
        # extract features. Apply PROMPT_ONE_FEATURE
        return PROMPT_ONE_FEATURE.format(sample=sample)
    # extract features. Apply PROMPT_ONE_FEATURE
    return PROMPT_N_FEATURES.format(sample=sample, number=number)


def process_group(group_refs_filename, number, output_filename):
    """_summary_

    Args:
        group_refs_filename (_type_): path to list of exercises (.txt)
        output_filename (_type_): path to filename to store result in (.txt)
    """
    exercise_paths = load_list(group_refs_filename)
    sample = build_sample(exercise_paths)
    prompt = build_feature_prompt(sample, number)
    chatbot = AutoStoreChatBot()
    chatbot.set_model("gpt-4o-mini-2024-07-18")
    #chatbot = StubChatBot()
    answer = chatbot.bu_ask("classify", prompt)
    with open(output_filename, "wt") as file_out:
        file_out.write(answer)


def process_number(number):

    input_folder = "data/groups/"
    output_folder = f"data/learn/{number}feat"

    for i in range(5):
        filename_in = f"exercises-d{i}.txt"
        filename_out = f"group-feat{number}-d{i}.txt"
        input_path = os.path.join(input_folder, filename_in)
        output_path = os.path.join(output_folder, filename_out)
        process_group(input_path, number, output_path)
        




if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog='analyze')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_ft = subparsers.add_parser('features', help='Take a list of exercises and extract features')
    #parser_ft.add_argument("path", help="Path to file containing list of exercises")
    parser_ft.add_argument("-n", "--number", help="Number of features to extract", nargs="?", type=int, default=1)
    #parser_ft.add_argument("-o", "--output", help="Filaname to store output in.")
    parser_st = subparsers.add_parser('subgroups', help='Take a list of exercises and subdivide it')
    parser_st.add_argument("path", help="Path to file containing list of exercises")


    args = parser.parse_args()

    if args.subcommand == "features":
        process_number(args.number)
        pass
    if args.subcommand == "subgroups":
        exercise_paths = load_list(args.path)
        #TODO:
        pass

    pass
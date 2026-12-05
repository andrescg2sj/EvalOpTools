
import os


END_LINE = "\n"

EVALUATOR_PATH = os.path.expanduser("~/phd-prj/external/mcq-llm-autoeval")

PROMPTS_PATH = os.path.join(EVALUATOR_PATH, "config/prompts")

OPTIMIZATION_RUNS_FOLDER = "data/ape/runs"
EVALS_FOLDER = "data/ape/evals"

RECORDS_FILENAME = "record.csv"

DFLT_RECORDS_PATH = os.path.join(OPTIMIZATION_RUNS_FOLDER, RECORDS_FILENAME)

#EVALUATIONS_SAMPLE = "data/ape/evals/eval5.csv"
#EVALUATIONS_SAMPLE = "data/ape/evals/eval10.csv"
#EVALUATIONS_SAMPLE = "data/ape/evals/eval20.csv"
#SAMPLE_DIST = {"1":3, "2":1,"3":1}
#SAMPLE_DIST = {"1":6, "2":2,"3":2}
#SAMPLE_DIST = {"1":14, "2":3,"3":3}

#These presets are specifically intended for `distinct-options`
SAMPLE_DIST_PRESETS = {
    "preset5": {"1":3, "2":1,"3":1},
    "preset10": {"1":6, "2":2,"3":2},
    "preset20": {"1":14, "2":3,"3":3}
    }

SAMPLE_DIST = SAMPLE_DIST_PRESETS["preset20"]

BACKUPS_FOLDER = "data/ape/backups"

MODEL_LABELS = os.path.join(EVALUATOR_PATH, "data/model_labels/")

ITERS_ROOT = os.path.join(MODEL_LABELS, "ape")


#See the original prompt in 20260605 backup of revlearn.
META_PROMPT_TEMPLATE = """
Crea un nuevo prompt. {topic}. Pero debe ser distinto a los anteriores prompts. El nuevo prompt debería ser tal que obtenga la puntuación {target} posible.

Repito: Tu tarea es únicamente escribir un nuevo prompt en texto plano. No añadas ningún comentario al comienzo ni al final. Tampoco añadas la puntuación estimada.
{modifiers}

{previous_attempts}
"""

# Prompt Generation Modifiers
#############################
PGEN_CONFIG = { "distinct-options": {
    "topic": "El prompt debe pregunte por las diferences entre opciones de la MCQ",
    "modifiers": ["",
        "El prompt debe ser distinto a los mostrados como ejemplo, instruyendo al evaluador automático para fijarse en algún detalle técnico",
        "El prompt debe ser más extenso que los ejemplos anteriores.",
        "El prompt debe instruir al evaluador automático haciendo énfasis en que permisivo, siendo más propenso a declarar que las opciones son distintas entre sí."]
    },
    "correct-answer" :  {
        #OBS. está mal redactado ('pregunte' en lugar de 'pregunar')
        "topic" : "El prompt debe pregunte acerca de si hay entre las opciones de la MCQ una que sea correcta, y si es correcta la opción marcada como tal",
        "modifiers" : ["",                         
            "El prompt debe ser distinto a los mostrados como ejemplo, instruyendo al evaluador automático para fijarse en algún detalle técnico",
            "El prompt debe ser más extenso que los ejemplos anteriores."]
    },
    "obviously-wrong" : {
        "topic" : """El objetivo del prompt es interrogar acerca de si existen opciones obviamente erróneas, es decir, si hay opciones que sean fácilmente descartables por un estudiante con pocos conocimientos""",
        "modifiers" : ["",                         
            "El prompt debe ser distinto a los mostrados como ejemplo, instruyendo al evaluador automático para fijarse en algún detalle técnico",
            "El prompt debe ser más extenso que los ejemplos anteriores."]

    },
    "enough-info": {
        "topic": "El objetivo del prompt es interrogar acerca de si la MCQ proporciona suficiente contexto y suficiente información para responder a la pregunta",
        "modifiers": ["",                         
            "El prompt debe ser distinto a los mostrados como ejemplo, instruyendo al evaluador automático para fijarse en algún detalle técnico",
            "El prompt debe ser más extenso que los ejemplos anteriores."]
    },
    "code-correctness": {
        "topic": "El objetivo del prompt es interrogar acerca de si hay un bloque de código adjunto al enunciado de la MCQ, y si dicho bloque de código es correcto es correcto lógica y sintácticamente.",
        "modifiers": ["",                         
            "El prompt debe ser distinto a los mostrados como ejemplo, instruyendo al evaluador automático para fijarse en algún detalle técnico",
            "El prompt debe ser más extenso que los ejemplos anteriores."]
    }
}




#legacy. Used for criteria 12 (distinct-options)
#SYSTEM_PROMPT = "Eres un asistente de alta calidad para el aprendizaje de la ingeniería y la programación. El contexto es un sistema de optimización para la generación de preguntas de opción múltiple (MCQ)."


SYSTEM_PROMPT = """Eres un asistente de alta calidad para el aprendizaje de la ingeniería y la programación. El contexto es un sistema de optimización para la generación de preguntas de opción múltiple (MCQ).  
Una MCQ está compuesta de un enunciado (stem) una clave (key) y varios distractores (distractors)."""




EXC_PREFIX = "andres/20251210-round3/chain03/"


def exercise_to_Ramesh_et_al_2024(exercise):

    ramesh_exercise = {
        "question": exercise["question"],
        "choices" : []
    }
    ramesh_exercise["choices"] = [
        {"choice": opt["text"], 
         "correct": str(opt["score"] > 0).lower()
        } for opt in exercise["options"]
    ]
    return ramesh_exercise


def inverse_qID(ramesh_qID):
    """Convert questionID identifiers used for exercises in Ramesh Experiment to references used in Labeler/LabeLearn
    """
    return EXC_PREFIX + ramesh_qID[:-len("_rms")]+".json" 

def qID_from_excrp(rel_path):
    """Transform relative_path (LabeLearn)"""
    filename = rel_path[len(EXC_PREFIX):]
    basename = filename[:-len(".json")] 
    return basename + "_rms"

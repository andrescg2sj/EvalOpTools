#!/bin/bash
#
# Arguments:
#
# $1: iter path (e.g. data/model_labels/ape/.../)
# $2: criteria number

#TODO: uncomment the following line and set the value to the directory where the automatic evaluator is installed.
#AUTOEVAL_PATH=~/mlautoeval-d/

MCQS_PATH=data/mcqs/round3/

if [[ -z "$AUTOEVAL_PATH" ]]; then
    echo "You need to set AUTOEVAL_PATH to the path where the evaluator is stored."
    exit 1
fi

cd $AUTOEVAL_PATH
source venv/bin/activate
python src/main.py models.model_gpt $1 --mcqs $MCQS_PATH   --criteria "($2)"
cd -
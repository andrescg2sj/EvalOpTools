# EvalOpTools
Tools for optimization of automatic evaluation of IA generated MCQs.

This tool is being developed as a part of a doctoral research.

## Setup

Please see the [Setup instructions in the Wiki](https://github.com/andrescg2sj/EvalOpTools/wiki#setup-linux)

## Configure API Key

Before using the application, you will need to write your own OpenAI API key into the file: `config/api_keys.json`.

## Other configurations

Before using this tool, you will need to install [MLAutoeval-D](https://github.com/andrescg2sj/MLAutoeval-D) in your computer, and **modify the file** `scripts/benchmark.sh` in EvalOpTools to set the variable `AUTOEVAL_PATH` to the path where MLAutoeval-D is installed. 

Beware that **executing EvalOpTools will overwrite the prompts of the specified criteria in that installation**.

The automatic prompt optimization tool can be executed using the module module `evaloptools.ape.optimizer`.

The subcriteria tool is contained the module `evaloptools.subcriteria`.

## Developer notes

This project is forked from [MCQFactory](https://github.com/andrescg2sj/MCQFactory). Most of the code in `evaloptools` package is reused and modified from the `mcqfactory` package, but the name was changed to avoid confusion.

In future development stages, both projects should be revised to extract common code and name everything properly.

## Other information

Visit our [project website](https://langproc.learninglab.es/) for more information.

Contact: `andrescandido.g at opendeusto dot es`



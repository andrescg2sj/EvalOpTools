"""
Prompt optimizer
    
"""


import argparse
import os
from evaloptools.ape.config import   PGEN_CONFIG, SAMPLE_DIST_PRESETS, SYSTEM_PROMPT
from evaloptools.ape.main import BY_NUMBER, NO_GENERATION, SELECTED_MODEL, TARGET_SCORE, TokenCounter, get_prompt_path, load_previous_prompts, optimize_prompt, process, test_meta_prompt, write_file, write_log, counter
from evaloptools.ape.metrics import generate_record
from evaloptools.ape.util import load_file
from evaloptools.generation.extchatbots import StubChatBot
from evaloptools.generation.oaichatbot import StoredOAIChatBot

#counter = TokenCounter()

# criteria: question_code
QUESTION_CODES = {12: 'distinct-options',
                 13: 'correct-answer',
                 14: 'obviously-wrong',
                 15: 'enough-info',
                 16: 'code-correctness'}


class OptimizationController:

    def __init__(self, optimization="minimize", function="quantity", stop_conditions={"target-score":0}):
        self.optimization = optimization
        self.function = function

        self.iter_num = 0
        #self.iter_limit = -1
        self.stop_conditions = stop_conditions
        self.started = False
        pass

    def step(self):
        pass

    def allow_generation(self):
        return self.stop_conditions.get("generation", True)
    
    def advance(self):
        #TODO: re-implement this class as an iterator.
        self.started = True
        self.iter_num += 1

    def offset(self, iter_num):
        self.iter_num = iter_num

    def score_reached(self, score):
        if not self.started:
            return False
        if self.optimization == "maximize":
            return score >= self.stop_conditions["target-score"]
        elif self.optimization == "minimize":
            return score <= self.stop_conditions["target-score"]
        #TODO: Warning. Unknown optimization mode
        return False
    

    def finished(self, last_score):
        """_summary_

        Returns:
            bool: True if stop condition is met.
        """
        finished = False
        for key in self.stop_conditions:

            if key ==  "target-score":
                finished |= self.score_reached(last_score)
            elif key == "iter-limit":
                finished |= (self.iter_num >= self.stop_conditions["iter-limit"])

            if finished:
                return True
        return finished

    
            
def test_run(ctl: OptimizationController, crit_num, distribution : dict):
    last_score = 0


    testbot = StubChatBot()
    #write_log(ctl.iter_num, SELECTED_MODEL, distribution)
    while not ctl.finished(last_score):
        prompt_path = get_prompt_path(ctl.iter_num)
        if os.path.exists(prompt_path):
            print("loading:", prompt_path)
            #prompt = load_file(prompt_path)
        else:
            if not ctl.allow_generation():
                print("No existing prompts available. Stop.")
                break
            prompt = optimize_prompt(ctl.iter_num, chatbot=testbot)
            #write_file(prompt_path, prompt)
            print("New prompt (test - not written):", prompt_path)
        
        #last_score = process(prompt, prompt_path, ctl.iter_num, crit_num, distribution=distribution)

        ctl.advance()
    print("Finished.")



def run(ctl: OptimizationController, crit_num, parameter : str, distribution : dict):
    last_score = 0

    prompts = load_previous_prompts()
    ctl.offset(len(prompts))
    
    chatbot = StoredOAIChatBot(system_role=SYSTEM_PROMPT,model=SELECTED_MODEL)
    config = PGEN_CONFIG[QUESTION_CODES[crit_num]]

    write_log(ctl.iter_num, SELECTED_MODEL, distribution)
    while not ctl.finished(last_score):
        prompt_path = get_prompt_path(ctl.iter_num)
        if os.path.exists(prompt_path):
            prompt = load_file(prompt_path)
        else:
            if not ctl.allow_generation():
                print("No existing prompts available. Stop.")
                break
            prompt = optimize_prompt(ctl.iter_num, config=config,
                                     mode=ctl.optimization,   
                                    chatbot=chatbot)
            write_file(prompt_path, prompt)
            print("New prompt written:", prompt_path)
        print("input tokens (total):", counter.total_input_tokens)
        print("output tokens (total):", counter.total_output_tokens)
        
        last_score = process(prompt, prompt_path, ctl.iter_num, crit_num, parameter=parameter, distribution=distribution)

        ctl.advance()
    print("Finished.")


def make_controller(args):
    conditions = {}
    if args.limit > 1:
        args.stopmode = BY_NUMBER
    if args.stopmode == BY_NUMBER:
        conditions["iter-limit"] = args.limit
    elif args.stopmode == NO_GENERATION:
        conditions["generation"] = False
    elif args.stopmode == TARGET_SCORE:
        conditions["target-score"] = 1

    if args.parameter == "f1":
        opt_mode = "maximize"
    else:
        opt_mode = "minimize"

    return OptimizationController(optimization=opt_mode, function=args.parameter,stop_conditions=conditions)





def main():
    parser = argparse.ArgumentParser(prog='benchmark-ape')
    parser.add_argument("-c", "--chatbot",choices=["openai", "stub"],default="openai")
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_run = subparsers.add_parser('run', help='run optimization')
    parser_run.add_argument("-r", "--restart",action="store_true")
    parser_run.add_argument("-s", "--stopmode",choices=[BY_NUMBER,TARGET_SCORE, NO_GENERATION], default=TARGET_SCORE)
    parser_run.add_argument("-l", "--limit",type=int, default=1)
    parser_run.add_argument("-e", "--eval", required=True)
    parser_run.add_argument("-p", "--parameter",choices=["basic","quantity", "f1"], help="parameter to be optimized")
    parser_run.add_argument("-t", "--test", action="store_true")
    parser_run.add_argument("-c", "--criteria", type=int, help="criteria number")
    parser_step = subparsers.add_parser('step', help='run one step of optimization')
    parser_step.add_argument("-n","--number", type=int)
    parser_tst = subparsers.add_parser('test')
    parser_tst.add_argument("item")


    args = parser.parse_args()
    if args.subcommand == "run":
        ctl = make_controller(args)
        if args.eval.isdigit():
            dist = int(args.eval)
        else:
            dist = SAMPLE_DIST_PRESETS[args.eval]
        if args.test:
            test_run(ctl, args.criteria, dist)
        else:
            run(ctl, args.criteria, args.parameter, dist)

    elif args.subcommand == "step":
        if args.number is None:
            prompts = load_previous_prompts()
            iter_num = len(prompts)
        
            #run_step(iter_num, crit_num)
        else:
            iter_num = args.number
            print("Running again:", iter_num)
            #run_again(iter_num, crit_num)
    elif args.subcommand == "test":
        if args.item == "metaprompt":
            test_meta_prompt("maximize")
            pass


if __name__ == "__main__":
    main()
    #generate_record(12, "f1")

import csv
import json


from evaloptools.generation.oaichatbot import OpenAIChatBot
from evaloptools.utils.text.basic import escape
from evaloptools.utils.utils import gen_timestamp, simple_fingerprint
from evaloptools.generation.config import SYSTEM_ROLE


#DEFAULT_SYSTEM_ROLE = "Eres un asistente en un curso introductorio sobre programación y pensamiento computacional. El lenguaje de programación usado es Python"

MODELS_PATH = "data/models/models.json"

class Backup:

    def __init__(self, path):
        self.filepath = path

    def store(self, key, content):
        timestamp = gen_timestamp()
        with open(self.filepath, "at") as file_out:
            csvwriter = csv.writer(file_out)
            csvwriter.writerow([timestamp, key,escape(content)])







class Generator:

    def __init__(self, chatbot=None):
        self.model_id = "1"
        #self.temperature = temperature
        if chatbot:
            self.chatbot =chatbot
        else:
            self.chatbot = OpenAIChatBot(SYSTEM_ROLE)
        self.prompt = None
        
        

    def build_prompt(self):
        #deprected
        tema = "estructuras de control"
        self.prompt = f"Escribe una pregunta de test para un curso introductorio de Python. Escribe primero la pregunta. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"
        return self.prompt
    
    def generate_model_fingerprint(self):
        #desc = json.dumps({"temperature":self.temperature, "prompt":self.prompt})
        desc = json.dumps(self.description())
        return self.model_id +"-"+ simple_fingerprint(desc)
    
    def description(self):
        data = self.chatbot.description().copy()
        data["prompt"] = self.prompt
        return data

    def set_prompt(self, prompt):
        self.prompt = prompt

    
    def run_request(self):
        if not self.prompt:
            raise RuntimeError("Prompt is not set")
        #prompt = self.build_prompt()
        #model_stamp = self.store_model_stamp()

        #answer = request(self.prompt, self.temperature)
        answer = self.chatbot.ask(self.prompt)
        return answer


def store_json(data):
    with open(MODELS_PATH, "at") as file_out:
        str_json = json.dumps(data)
        if file_out.tell() > 0:
            file_out.write(",")
            file_out.write(str_json+"\n")


class BUGenerator(Generator):

    def __init__(self,  store=None,chatbot=None):
        Generator.__init__(self,chatbot)
        if not store:
            store = "model-%s.csv" % gen_timestamp()
        self.backup = Backup(store)
        self.backup.store("setup",json.dumps(self.description()))

    def store_model_stamp(self):
        self.backup.store("temperature", "%.1f" % self.chatbot.temperature)
        self.backup.store("prompt", self.prompt)
        model_fgprint = self.generate_model_fingerprint()
        self.backup.store("model-fingerprint", model_fgprint)
    
    def set_prompt(self, prompt):
        super().set_prompt(prompt)
        self.store_model_stamp()

    def run_request(self):
        answer = super().run_request()
        self.backup.store("answer", answer)
        return answer

    def request(self, prompt):
        self.set_prompt(prompt)
        return self.run_request()



# cf. generation/llmgen.py


"""
Obs: El backup debería ser una clase abstracta,
que represente distintas formas de almacenar datos, ya sea en disco, BD, etc. 

TODO: all registers should be linked with the pipeline identifier.
# Is this done at class level, BD level, both, somewhere else? 
#Obs: it can be done inside Pipeline class.

- [ ] Shouldn't AutoStoreChatBot overwrite ask() (with a call to bu_ask())?
"""
from evaloptools.generation.extchatbots import AutoStoreChatBot
from evaloptools.generation.config import SYSTEM_ROLE
from evaloptools.pipeline.plstorage import Storage
from abc import ABC, abstractmethod


class OutputConsumer:


    def consume(self, output : str, metadata =dict()):
        """
        return: None 
        """
        pass

class NullConsumer(OutputConsumer):

    def __init__(self):
        pass

class BufferConsumer(OutputConsumer):

    def __init__(self, chained : OutputConsumer = None):
        self.buffer = None
        self.metadata = None
        self.chained = chained

    def consume(self, output : str, metadata =dict()):
        """
        return: None 
        """
        self.buffer = output
        self.metadata = metadata
        if self.chained:
            self.chained.consume(output, metadata)




    

#TODO: Abstract class? (see package abc)
class Pipeline:


    def __init__(self, name, storage : Storage, config = {}):
        #self.chatbot = AutoChatBot()
        if "system-prompt" in config:
            self.chatbot = AutoStoreChatBot(config["system-prompt"], storage)
        else:
            self.chatbot = AutoStoreChatBot(SYSTEM_ROLE, storage)

        self.storage = storage
        self.name = name
        self.storage.default_scope = self.name
        self.storage.store("pipeline", self.name)

        if "generative-model" in config:
            self.change_generative_model(config["generative-model"])

        pass

    def set_chatbot(self, chatbot: AutoStoreChatBot):
        self.chatbot = chatbot
        self.chatbot.set_storage(self.storage)

    def change_generative_model(self,model_name):
        self.chatbot.set_model(model_name)



    def ask(self, request_id, prompt):
        return self.chatbot.bu_ask(request_id, prompt)

    #def store(self, key,value):
    #    self.storage.store(self.name, key, value)
    #    pass


    def run(self, input_data : dict, output: OutputConsumer, metadata=dict()):
        """
        To be overriden in subclasses
        """
        pass

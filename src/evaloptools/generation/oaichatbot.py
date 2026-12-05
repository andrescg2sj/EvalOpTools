

from openai import OpenAI

from evaloptools.generation.chatbot import ChatBotImpl, GenericChatBot
from evaloptools.generation.extchatbots import AutoStoreChatBot
from evaloptools.pipeline.plstorage import Storage


class OpenAIImpl(ChatBotImpl):

    def __init__(self, model="gpt-3.5-turbo", temperature=0.7):
        super().__init__()

        self.model = model
        self.temperature  = temperature   
                                       
        self.client = OpenAI()
        self.input_tokens = 0
        self.output_tokens = 0


    def set_model(self, model_name):
        #TODO: check valid name?
        self.model = model_name

        
    def description(self):
        return {"model":self.model, "temperature":self.temperature}


    def token_usage(self):
        return self.input_tokens, self.output_tokens
   
    def converse(self, messages,temp=None):
        #model = "gpt-3.5-turbo"

        if not temp:
            temp = self.temperature

        #TODO: Do we spend tokens if we reinitialize this?
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temp
        )

        # Token metrics:
        self.input_tokens += completion.usage.prompt_tokens
        self.output_tokens += completion.usage.completion_tokens

        #TODO: What to do with the rest of choices?
        return completion.choices[0].message.content
 


class OpenAIChatBot(GenericChatBot):

    def __init__(self, system_role,model="gpt-3.5-turbo", temperature=0.7):
        super().__init__(system_role = system_role, 
                         implementation = OpenAIImpl(model=model,temperature=temperature))
        
        
class StoredOAIChatBot(AutoStoreChatBot):

    def __init__(self, system_role,model="gpt-3.5-turbo", temperature=0.7, storage : Storage = None):
        super().__init__(system_role = system_role, 
                         implementation = OpenAIImpl(model=model,temperature=temperature),
                         storage = storage)
        

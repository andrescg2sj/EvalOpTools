


import json


class ChatBotImpl:
    pass


    def converse(self, messages, temp=None):
        """To be implemented
        
        Returns:
            str: answer
        """
        return ""
    
    def set_model(self, model_spec):
        """To be implemented"""

    def token_usage(self):
        """_summary_

        Returns:
            int, int: input tokens, output tokens
        """
        return 0,0


class StubImpl(ChatBotImpl):
    """
    For testing purposes
    """

    DEFAULT_STUB_MSG = "THIS IS A STUB RESPONSES FOR MESSAGE"

    def __init__(self, stub_message = DEFAULT_STUB_MSG):
        self.stub_message = stub_message

    def converse(self, messages, temp=None):
        try:
            return self.stub_message+":" +messages[-1]["content"]
        except:
            return "THIS IS A STUB RESPONSES FOR A VOID OR MALFORMED MESSAGE."





class GenericChatBot:

    def __init__(self, system_role : str, implementation : ChatBotImpl = None):
        self.system_role = system_role
        self.impl = implementation
        self.restart()
        pass


    def restart(self,system_role=None):
        if system_role is not None:
            self.system_role = system_role

        self.messages = [
                {"role": "system", "content": self.system_role}
            ]

    def ask(self, prompt):
        """Add prompt to context, send query, add to context and return answer.
        
        Returns:
            str: answer
        """
        self.messages.append( {"role":"user","content":prompt})
        answer = self.impl.converse(self.messages)
        self.messages.append({"role":"assistant","content":answer})
        return answer
    
    def set_model(self, model_spec):
        self.impl.set_model(model_spec)
    
    def description(self):
        desc = self.impl.description()
        desc["system-role"] = self.system_role
        return desc

    def token_usage(self):
        return self.impl.token_usage()


    def dump_messages(self, file_out):
        json.dump(self.messages, file_out)

    def load_messages(self, file_in):
        self.messages = json.load(file_in)




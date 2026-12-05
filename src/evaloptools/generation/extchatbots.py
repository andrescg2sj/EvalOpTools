

from evaloptools.generation.chatbot import GenericChatBot, StubImpl
from evaloptools.generation.config import SYSTEM_ROLE
from evaloptools.pipeline.plstorage import CSVStorage, Storage
from evaloptools.utils.utils import gen_timestamp

def auto_storage_filename():
    return "out/chatbots/" + gen_timestamp()+ "-backup.csv"
     


class AutoStoreChatBot(GenericChatBot):

    def __init__(self, system_role = SYSTEM_ROLE, 
                 storage : Storage = None, 
                 implementation = StubImpl()):
        super().__init__(system_role, implementation=implementation)
        if storage is None:       
            storage = CSVStorage(filename=auto_storage_filename())
        self.storage = storage
        self.storage.store("system", self.system_role)

    def set_storage(self, storage: Storage):
        self.storage = storage


    def bu_ask(self, request_id, prompt):
        self.storage.store(request_id + "/request", prompt)
        answer = self.ask(prompt)
        self.storage.store(request_id + "/answer", answer)
        return answer



class StubChatBot(AutoStoreChatBot):


    def __init__(self, stub_message = StubImpl.DEFAULT_STUB_MSG, system_role = SYSTEM_ROLE, storage : Storage = Storage()):
        super().__init__(system_role=system_role, storage = storage, 
                         implementation=StubImpl(stub_message=stub_message))
        self.stub_message = stub_message


    
    



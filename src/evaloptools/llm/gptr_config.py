
import os, json

#CHATBOT_CONFIG="stub"
#CHATBOT_CONFIG="lowcost"
CHATBOT_CONFIG="openai"

CONFIG_PATH = "config/api_keys.json"

if not "OPENAI_API_KEY" in os.environ:
    with open(CONFIG_PATH) as input:
        data = json.load(input)
        pass
    os.environ["OPENAI_API_KEY"] = data["OPENAI_API_KEY"]


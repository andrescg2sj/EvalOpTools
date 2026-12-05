from datetime import datetime

import hashlib

def gen_timestamp(date=None):
    if not date:
        date = datetime.now()
    return date.strftime("%Y%02m%02d-%H%02M%02S")


# See:
# https://platform.openai.com/docs/advanced-usage/reproducible-outputs

FINGERPRINT_LENGTH = 16


def simple_fingerprint(text):
    fullhash = hashlib.sha1(text.encode("UTF-8")).hexdigest()
    return fullhash[:FINGERPRINT_LENGTH]




    



SEPARATOR_LEN = 20


def unescape(text):
    return text.replace("\\n", "\n")


def truncate(text,length=10):
    if len(text) > length:
        return text[:length] +"..."
    return text


def escape(text):
    return text.replace("\n", "\\n")




def load_list(filename):
    with open(filename, "rt") as file_in:
        return [line.strip() for line in file_in if line.strip() != ""]


def separator(size = SEPARATOR_LEN):
    return "-"*size


def left_truncate(text, size_limit=20):
    if len(text) < size_limit:
        return text
    return "..."+ text[:-size_limit]
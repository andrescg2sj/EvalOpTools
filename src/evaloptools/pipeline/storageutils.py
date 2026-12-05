import csv
from evaloptools.pipeline.plstorage import Storage, CSVStorage
from evaloptools.utils.text.basic import unescape

ALL = -1

class PrintStorage(Storage):

    def __init__(self, default_scope=""):
        super().__init__(default_scope=default_scope)

    def store(self, key : str, value, scope : str = None):
        """
        """
        print(f"key:{key}, value:{value}, scope:{scope}")
        pass


class CSVStorageReader:

    def __init__(self, filename):
        self.registers = []
        with open(filename, "rt") as file_in:
            csvreader = csv.reader(file_in)

            for row in csvreader:
                unescaped = [unescape(item) for item in row]
                data = dict(zip(CSVStorage.COLUMNS,unescaped))
                self.registers.append(data)

    def show(self, number=ALL):

        registers = self.registers
        if number != ALL:
            registers = self.registers[:number]
        for register in registers:
            
            for key in CSVStorage.COLUMNS:
                try:
                    print(f"{key}:", register[key])
                except KeyError as e:
                    print("Could not resolve key:", str(e))
            print()

    def _get_register(self, key):
        for register in self.registers:
            if register["key"] == key:
                return register
        return None

    def get(self, key, default = None):
        register = self._get_register(key)
        if register is None:
            return default
        return register["value"]


    #DEPRECATED
    @staticmethod
    def showfile(filename):
        with open(filename, "rt") as file_in:
            csvreader = csv.reader(file_in)
            for row in csvreader:
                data = dict(zip(CSVStorage.COLUMNS,row))
                for key in CSVStorage.COLUMNS:
                    try:
                        print(f"{key}:", unescape(data[key]))
                    except KeyError as e:
                        print("Could not resolve key:", str(e))
                print()


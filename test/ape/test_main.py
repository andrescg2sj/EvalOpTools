import unittest

from evaloptools.ape.main import create_sample_as_file, generate_question_file, load_file
from evaloptools.ape.samples import load_table

class TestMain(unittest.TestCase):


    def test_generate_question_file(self):
        prompt = "¿Existe una respuesta correcta en términos de hechos entre las opciones de la pregunta? ¿Es correcta la clave de respuesta?"
        output_filename = "data/test/question_7.txt"
        generate_question_file(output_filename, prompt)
        generated = load_file(output_filename).strip()
        reference = load_file("data/ape/base/correct-answer/question_7.txt").strip()
        self.assertEqual(generated, reference, "Question was not generated as expected.")


    def test_create_sample(self):
        src_path = "data/ape/examples/eval-crit12.csv"
        target_filename = "data/test/eval-sample1.csv"
        size = 10
        create_sample_as_file(src_path, target_filename, 
                          size, key = "criteria 12")
        table = load_table(target_filename)
        for key in table.keys():
            self.assertEqual(size, len(table[key]), f"Unexpected size of column {key} in table")


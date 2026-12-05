

import os
import unittest

from evaloptools.ape.config import EVALS_FOLDER
from evaloptools.ape.main import create_sample_as_file
from evaloptools.ape.samples import create_compound_sample, load_table, random_sample, write_table

def reshape(table, key, values):
    reshaped = dict()
    for k, v in zip(table[key], table[values]):
        reshaped[k] = v
    return reshaped


class TestSamples(unittest.TestCase):

    def setUp(self):
        self.example_table =load_table(os.path.join(EVALS_FOLDER, "evaluation.csv"))

    def test_load_table(self):
        table = load_table("data/ape/test/evaluation.csv")
        self.assertNotIn("", table["auto 12"], "Empty values")

    def test_create_sample(self):
        
        example_test = reshape(self.example_table, "questionID", "criteria 12")
        sample = create_compound_sample(self.example_table , "criteria 12", {"1":3, "2":1,"3": 1})
        s_test = reshape(sample, "questionID", "criteria 12")
        for key in s_test.keys():
            self.assertEqual(example_test[key], s_test[key], "Malformed sample")

        z = sum([int(x) for x in sample["criteria 12"]])
        self.assertEqual(z, 8, "Checksum failed")
        self.assertEqual(len(sample["criteria 12"]), 5, "Wrong number of elements")

    def test_random_sample(self):
    
        
        sample1 = random_sample(self.example_table , 5)
        sample2 = random_sample(self.example_table , 5)
        self.assertEqual(len(sample1["auto 12"]), 5)
        self.assertEqual(len(sample1["criteria 12"]), 5)
        self.assertEqual(len(sample2["criteria 12"]), 5)
        self.assertEqual(len(sample2["auto 12"]), 5)
        self.assertNotEqual(sample1["criteria 12"],sample2["criteria 12"])

    def test_write_table(self):
        sample1 = random_sample(self.example_table , 6)
        filename = "data/test/sample1.csv"
        write_table(filename, sample1)
        sample2 = load_table(filename)
        headers = sample1.keys()
        for key in headers:
            self.assertEqual(sample1[key],sample2[key])



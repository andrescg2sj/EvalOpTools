import os
import unittest

from evaloptools.ape.manage import copy_best_prompts, get_best_prompt_filenames
from evaloptools.ape.util import load_prompt_pairs


class TestManage(unittest.TestCase):


    def test_select_best(self):

        filenames = ["prompt-9.txt",
                "prompt-23.txt",
                "prompt-90.txt",
                "prompt-24.txt",
                "prompt-19.txt",
                "prompt-7.txt",
                "prompt-36.txt",
                "prompt-89.txt",
                "prompt-68.txt",
                "prompt-52.txt",
                "prompt-44.txt",
                "prompt-73.txt",
                "prompt-30.txt",
                "prompt-77.txt",
                "prompt-58.txt",
                "prompt-54.txt",
                "prompt-33.txt",
                "prompt-92.txt",
                ]
 
        
        ratings_path = "data/ape/backups/AA-100/metrics2.csv" 
        selected =  get_best_prompt_filenames(ratings_path, 18, parameter="f1")
        self.assertEqual(len(filenames),len(selected), "The sizes should be equal")
        self.assertEqual(set(filenames), set(selected), "The sets should be equal")

    def test_load_prompt_pairs(self):
        ratings_path = "data/ape/backups/AA-100/metrics2.csv" 
        pairs = load_prompt_pairs(ratings_path, parameter="f1", format="csv")
        pass


    def test_copy_best_prompts(self):
        test_src_path = "data/test/backup/src"
        test_dst_path = "data/test/backup/dst"
        number = 5
        ratings_filename = os.path.join(test_src_path, "record.csv")
        report_filename = os.path.join(test_dst_path, "selection.txt") 
        copy_best_prompts(test_src_path, test_dst_path, number,
                                        ratings_filename=ratings_filename, 
                                        parameter="f1",
                                        report_filename=report_filename)
        self.assertTrue(os.path.exists(report_filename))
        self.assertEqual(number+1, len(os.listdir(test_dst_path)), "Wrong number of files in destination.")

        pass
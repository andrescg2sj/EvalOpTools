
import unittest

from evaloptools.ape.optimizer import OptimizationController

class TestOptimizationController(unittest.TestCase):


    def test_finished(self):

        #minimize
        ctl = OptimizationController(stop_conditions={"target-score":10})
        self.assertFalse(ctl.finished(0), "Not started yet. should return false")

        for score in range(20,11,-1):
            ctl.advance()
            self.assertFalse(ctl.finished(score))

        self.assertTrue(ctl.finished(10))
        self.assertTrue(ctl.finished(9))

        #maximize
        ctl = OptimizationController(optimization="maximize",stop_conditions={"target-score":1})
        for i in range(10):
            score = i/10.0
            self.assertFalse(ctl.finished(score), f"testing score {score}")
            ctl.advance()
        
    
        self.assertTrue(ctl.finished(1))
        self.assertTrue(ctl.finished(1.1))
        self.assertTrue(ctl.finished(1.2))


        #maximize, iteration limit
        ctl = OptimizationController(optimization="maximize",stop_conditions={"target-score":1,"iter-limit":10})
        for i in range(10):
            score = i/10.0
            self.assertFalse(ctl.finished(score), f"testing score {score}")
            ctl.advance()
        
   
        self.assertTrue(ctl.finished(0.5))


        #minimize, iteration limit
        ctl = OptimizationController(optimization="minimize",stop_conditions={"target-score":1,"iter-limit":10})
        for i in range(20,10,-1):
            
            self.assertFalse(ctl.finished(i), f"testing score {score}")
            ctl.advance()
        
   
        self.assertTrue(ctl.finished(20))


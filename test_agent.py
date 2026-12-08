import unittest
from app import similarity, agent_matches

class AgentLogicTests(unittest.TestCase):
    def setUp(self):
        self.lost = {"item":"Black wireless earbuds in charging case","details":"small oval case with scratch",
                     "category":"Electronics","color":"Black","location":"Library second floor","date":"2026-12-06"}
        self.match = {"kind":"found","item":"Black wireless earbuds case","details":"oval charging case",
                      "category":"Electronics","color":"Black","location":"Library second floor","date":"2026-12-06"}
        self.other = {"kind":"found","item":"Blue water bottle","details":"metal bottle",
                      "category":"Bottle","color":"Blue","location":"Cafeteria","date":"2026-12-01"}
    def test_matching_item_scores_higher(self):
        self.assertGreater(similarity(self.lost,self.match)[0], similarity(self.lost,self.other)[0])
    def test_exact_attributes_produce_reasons(self):
        score,reasons=similarity(self.lost,self.match)
        self.assertIn("same item category",reasons)
        self.assertIn("same colour",reasons)
        self.assertGreaterEqual(score,65)
    def test_agent_sorts_descending(self):
        result=agent_matches(self.lost,[self.other,self.match])
        self.assertEqual(result[0]["row"],self.match)
        self.assertGreaterEqual(result[0]["score"],result[1]["score"])
if __name__=="__main__": unittest.main()

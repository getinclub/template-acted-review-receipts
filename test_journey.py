import unittest
from journey import assess
from monitor import A, B, EXPECTED_A, EXPECTED_B


class JourneyTests(unittest.TestCase):
    def check(self, args, expected):
        result = assess(*args)
        self.assertIs(type(result), tuple)
        self.assertEqual(result, expected)
        for value in result:
            self.assertIs(type(value), str)

    def test_control_a(self):
        self.check(A,EXPECTED_A)

    def test_delayed_b(self):
        self.check(B,EXPECTED_B)

    def test_handoff_can_be_only_evidence(self):
        self.check((0,120,5,None,None),("accepted","unverified","unverified"))

    def test_handoff_followed_by_receipt_is_not_completion(self):
        self.check((0,120,5,119,None),("accepted","on_time","unverified"))

    def test_attempt_without_receipt_is_unverified(self):
        self.check((0,120,5,None,(60,"confirmed")),("accepted","unverified","unverified"))
        self.check((0,120,None,None,(121,"rejected")),("unverified","unverified","unverified"))

    def test_receipt_and_attempt_without_handoff_prove_completion(self):
        self.check((0,120,None,35,(60,"confirmed")),("unverified","on_time","confirmed"))
        self.check((0,120,None,35,(60,"rejected")),("unverified","on_time","rejected"))

    def test_rejected_record_is_not_handoff_success(self):
        self.check((0,120,5,35,(60,"rejected")),("accepted","on_time","rejected"))

    def test_exact_attempt_expiry_with_timely_receipt(self):
        self.check((0,120,5,119,(120,"confirmed")),("accepted","on_time","expired_attempt"))
        self.check((0,120,5,119,(121,"rejected")),("accepted","on_time","expired_attempt"))
        self.check((0,120,5,119,(119,"confirmed")),("accepted","on_time","confirmed"))

    def test_exact_receipt_expiry_with_observed_attempt(self):
        self.check((0,120,5,120,(120,"confirmed")),("accepted","late","late_receipt"))
        self.check((0,120,5,120,(121,"rejected")),("accepted","late","late_receipt"))

    def test_late_receipt_without_attempt_do_not_infer_a_terminal_outcome(self):
        self.check((0,120,120,120,None),("accepted","late","unverified"))
        self.check((0,120,None,120,None),("unverified","late","unverified"))

    def test_absent_and_zero_are_different(self):
        self.check((0,1,None,None,None),("unverified","unverified","unverified"))
        self.check((0,1,0,0,(0,"confirmed")),("accepted","on_time","confirmed"))

    def test_currents_independent_and_large_ticks(self):
        big=10**120
        self.check((big,big+2,big,big+1,(big+1,"confirmed")),EXPECTED_A)
        self.check((big,big+2,None,None,None),("unverified","unverified","unverified"))
        self.check(A,EXPECTED_A)

    def test_chronology_across_gaps_and_even_expired_paths(self):
        for args in ((1,4,0,None,None),(1,4,None,0,None),(1,4,None,None,(0,"confirmed")),
                     (0,4,3,2,None),(0,4,None,3,(2,"rejected")),
                     (0,4,3,None,(2,"confirmed")),(0,4,5,6,(5,"rejected"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                assess(*args)

    def test_malformed_types_even_with_missing_evidence(self):
        class IntChild(int): pass
        class StrChild(str): pass
        class TupleChild(tuple): pass
        for issued, expires in ((-1,4),(0,-1),(4,4),(5,4),(True,4),(0,False),
                                (None,4),(0,None),(0,4.),(IntChild(0),4)):
            with self.subTest(issued=issued,expires=expires), self.assertRaises(ValueError):
                assess(issued,expires,None,None,None)
        for bad in (True,False,0.,-1,"0",IntChild(0)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    assess(0,4,bad,None,None)
                with self.assertRaises(ValueError):
                    assess(0,4,None,bad,None)
        for attempt in ((),(0,),[0,"confirmed"],TupleChild((0,"confirmed")),(None,"confirmed"),
                        (False,"confirmed"),(-1,"confirmed"),(1,True),(1,"Delivered"),
                        (1,StrChild("confirmed"))):
            with self.subTest(attempt=attempt), self.assertRaises(ValueError):
                assess(0,4,None,None,attempt)

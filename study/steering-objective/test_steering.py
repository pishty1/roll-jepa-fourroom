"""Synthetic contract tests. No scene, checkpoint, dataset or optimizer."""
import unittest

import torch
from steering import (DOWN, KEEP, LEFT, RIGHT, UP, Outcome, SteeringHead, apply_choice,
                      label, policy_inputs, prefer_push, steering_loss)


class SteeringTests(unittest.TestCase):
    def setUp(self):
        self.head = SteeringHead()
        self.x = torch.zeros(2, 384, requires_grad=True)
        self.y = torch.ones(2, 384, requires_grad=True)
        self.base = torch.zeros(2, 9, 2, requires_grad=True)

    def test_counterfactuals(self):
        miss, goal = Outcome(None), Outcome(70, 120)
        self.assertTrue(prefer_push(miss, goal))
        self.assertFalse(prefer_push(goal, miss))
        self.assertIsNone(prefer_push(miss, miss))
        self.assertTrue(prefer_push(goal, Outcome(61, 122.5)))
        self.assertFalse(prefer_push(goal, Outcome(60, 123)))
        self.assertTrue(prefer_push(goal, Outcome(70, 117.5)))
        self.assertFalse(prefer_push(goal, Outcome(71, 100)))
        self.assertFalse(prefer_push(goal, goal))

    def test_teacher_to_class(self):
        miss, goal = Outcome(None), Outcome(40, 90)
        self.assertEqual(label(dict(used=False)), (KEEP, 0.0))
        for axis, bias, expected in [(1,-.25,LEFT),(1,.25,RIGHT),(0,-.25,UP),(0,.25,DOWN)]:
            note = dict(used=True, axis=axis, bias=bias)
            self.assertEqual(label(note, (miss, goal)), (expected, .5))
            self.assertEqual(label(note, (goal, miss)), (KEEP, 0.0))
            self.assertIsNone(label(note, (miss, miss)))
            with self.assertRaises(ValueError):
                label(note)

    def test_initial_identity_and_prefix(self):
        class Fake:
            training = False
            def encode(self, camera):return camera
            def predict_action(self, now, state, goal):
                return torch.linspace(-2., 2., 32).view(1, 16, 2).expand(2, -1, -1)
            def denormalize_action(self, action):return action
        x,y,base = policy_inputs(Fake(), self.x, self.y)
        self.assertEqual(base.shape, (2,9,2))
        self.assertEqual(float(base.min()), -1.)
        self.assertTrue(torch.equal(self.head.actions(x,y,base), base))
        self.assertEqual(sum(p.numel() for p in self.head.parameters()), 101510)

    def test_clipping_and_direction(self):
        base = self.base.detach().clone()
        base[0,:,0] = -.9
        result = apply_choice(base,torch.tensor([LEFT, DOWN]),torch.tensor([1., .5]))
        self.assertTrue((result[0,:,0] == -1).all() and (result[1,:,1] == .25).all())
        self.assertTrue((result[0,:,1] == 0).all() and (result[1,:,0] == 0).all())

    def test_executed_prefix_and_gradients(self):
        base = self.base.detach().clone()
        base[0,:2,0] = -1
        base.requires_grad_()
        args = (self.head, self.x, self.y, base, torch.tensor([LEFT,KEEP]), torch.tensor([1.,0.]))
        loss, parts = steering_loss(*args,torch.tensor([2,9]))
        self.assertEqual(float(parts['applied']), 0.)
        self.assertEqual(float(parts['size']), .25)
        longer = steering_loss(*args,torch.tensor([9,9]))[1]
        self.assertGreater(float(longer['applied']), 0.)
        loss.backward()
        for x in [self.x,self.y,base]:
            self.assertIsNone(x.grad)
        grad = self.head.net[-1].bias.grad
        self.assertLess(float(grad[LEFT]), 0)
        self.assertLess(float(grad[5]), 0)
        self.assertTrue(torch.isfinite(grad).all())

    def test_keep_only_and_invalid(self):
        args = (self.head,self.x,self.y,self.base,torch.zeros(2,dtype=torch.long),torch.zeros(2))
        loss, parts = steering_loss(*args,torch.tensor([1,9]))
        self.assertTrue(torch.isfinite(loss))
        self.assertEqual(float(parts['size'] + parts['applied']), 0.)
        with self.assertRaises(ValueError):
            steering_loss(*args,torch.tensor([0,9]))


if __name__ == '__main__':
    torch.set_num_threads(1)
    unittest.main()

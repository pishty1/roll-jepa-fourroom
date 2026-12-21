"""Proposed FourRoom policy head. No data collection, loading or training on import."""
from dataclasses import dataclass
from math import isfinite

import torch
from torch import nn
from torch.nn import functional as F


@dataclass(frozen=True)
class Outcome:
    """First goal hit counted from the fork, and RGB-estimated travel to that hit."""
    hit: int | None
    pixels: float | None = None

    def __post_init__(self):
        if self.hit is None:
            if self.pixels is not None:
                raise ValueError("A miss has no travel-to-hit value")
        elif (not 1 <= self.hit <= 210 or self.pixels is None
              or not isfinite(self.pixels) or self.pixels < 0):
            raise ValueError("Expected a valid first hit and travel")


def prefer_push(original: Outcome, pushed: Outcome) -> bool | None:
    """For two completed branches. An unresolved pair is excluded, never a KEEP."""
    if original.hit is None:
        return True if pushed.hit is not None else None
    if pushed.hit is None:
        return False
    moves_saved = original.hit - pushed.hit
    pixels_saved = original.pixels - pushed.pixels
    return ((moves_saved >= 9 and pixels_saved >= -2.5)
            or (moves_saved >= 0 and pixels_saved >= 2.5))


# Screen coordinates. A training teacher's 'axis' is the forward axis.
KEEP, LEFT, RIGHT, UP, DOWN = range(5)
DIRECTIONS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))


def label(note, pair: tuple[Outcome, Outcome] | None = None):
    """Return class and magnitude in [0,1], or None to omit a double miss."""
    if not note["used"]:
        if pair is not None:
            raise ValueError("No proposed change to compare")
        return KEEP, 0.0
    if pair is None:
        raise ValueError("A proposed push needs its paired outcomes")
    better = prefer_push(*pair)
    if better is None:
        return None
    if not better:
        return KEEP, 0.0
    axis, bias = note["axis"], note["bias"]
    if axis not in (0, 1) or not 0 < abs(bias) <= 0.5:
        raise ValueError("Invalid teacher correction")
    direction = (LEFT if bias < 0 else RIGHT) if axis == 1 else (UP if bias < 0 else DOWN)
    return direction, 2.0 * abs(bias)


def apply_choice(base, choice, strength):
    """Add a single learned offset to the executable block, with native clipping."""
    vectors = base.new_tensor(DIRECTIONS)[choice]
    offset = vectors * (0.5 * strength.clamp(0, 1))[:, None]
    return (base + offset[:, None, :]).clamp(-1, 1)


class SteeringHead(nn.Module):
    """Only trainable component. Inputs are frozen photo codes and bounded moves."""
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(786, 128), nn.GELU(), nn.Linear(128, 6))
        # Initially reproduce the original policy for every observation.
        nn.init.zeros_(self.net[-1].weight)
        with torch.no_grad():
            self.net[-1].bias.copy_(torch.tensor([1., 0., 0., 0., 0., 0.5]))

    def forward(self, current, target, base):
        if current.shape != target.shape or current.shape != (len(base), 384) or base.shape[1:] != (9, 2):
            raise ValueError("Expected two [B,384] codes and [B,9,2] commands")
        features = torch.cat((current.detach(), target.detach(), base.detach().flatten(1)), dim=1)
        y = self.net(features)
        return y[:, :5], y[:, 5]

    @torch.no_grad()
    def actions(self, current, target, base):
        logits, strength = self(current, target, base)
        return apply_choice(base, logits.argmax(-1), strength)


@torch.no_grad()
def policy_inputs(model, camera, target_code):
    """Use the existing frozen epoch-44 model in eval mode, with the active goal."""
    if model.training:
        raise ValueError("The base policy must be in eval mode")
    current = model.encode(camera)
    prediction = model.predict_action(current, None, target_code)
    base = model.denormalize_action(prediction).clamp(-1, 1)[:, :9]
    return current.detach(), target_code.detach(), base.detach()


def steering_loss(head, current, target, base, choice, magnitude, length):
    """Mean classifier loss plus strength and applied-action losses on accepted pushes.

    length is the number of commands used by the selected branch before a switch,
    goal, budget limit or replan. Labels and commands are training constants.
    """
    base = base.detach()
    magnitude = magnitude.detach()
    n = len(base)
    if (not n or any(v.shape != (n,) for v in (choice, magnitude, length))
            or choice.dtype != torch.long or length.dtype != torch.long):
        raise ValueError("Expected nonempty batch with integer class and prefix length")
    positive = choice != KEEP
    if not (torch.isfinite(magnitude).all() and ((magnitude >= 0) & (magnitude <= 1)).all()
            and ((magnitude > 0) == positive).all() and ((choice >= 0) & (choice < 5)).all()
            and ((1 <= length) & (length <= 9)).all() and (base.abs() <= 1).all()):
        raise ValueError("Invalid choice, strength, prefix or base action")
    logits, strength = head(current, target, base)
    classify = F.cross_entropy(logits, choice)
    # Use the teacher direction for strength training, avoiding argmax in the loss.
    predicted = apply_choice(base, choice, strength)
    wanted = apply_choice(base, choice, magnitude)
    valid = torch.arange(9, device=base.device)[None, :] < length[:, None]
    # At most one coordinate differs. Divide by the maximum correction, 0.5.
    discrepancy = 2 * (predicted - wanted).abs().sum(dim=-1)
    per_row = (discrepancy * valid).sum(dim=1) / length
    count = positive.sum().clamp_min(1)
    applied = (per_row * positive).sum() / count
    # The unclipped scalar still has a gradient when the applied action saturates.
    size = ((strength - magnitude).square() * positive).sum() / count
    loss = classify + size + applied
    return loss, {"choice": classify.detach(), "size": size.detach(), "applied": applied.detach()}

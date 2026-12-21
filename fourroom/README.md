# FourRoom controller code

The root scripts verify the released scores using Python 3.10+ and the standard library. The replays work offline without a model. For the synthetic tests install NumPy and PyTorch and run these from the repository root.

```sh
python3 study/r0309/autonomous/tests.py
python3 study/steering-objective/test_steering.py
```

## What runs at each decision

[model.py](model.py) adapts the upstream policy to an active goal photo and two actions. The controller uses the first nine of 16 movements. The [navigator](../study/r0309/autonomous/navigator.py) can end the block early when a new room is reached. The [fresh-layout comparison](../study/fresh-doors/fresh_trial.py) runs the same policy with and without [current-picture steering](../study/short-memory/feedback.py).

The [pilot collector](../study/steering-objective/signal-pilot/collect.py) forks the simulator before a selected push and skips only that push in the waiting branch. The [verifier](../study/steering-objective/signal-pilot/verify_pairs.py) rebuilds actions and images, checks paths and writes training features and decisions. The [loss module](../study/steering-objective/steering.py) supplies the label rule, proposed head and loss. No fitted head is included.

## Optional runs with your own compatible weights

The public runners use the recorded layout manifests in cases.json. They replace the original local source registry and scheduling checks with explicit input and output directories. The public code and the original verification receipts therefore have different source hashes. The historical protocols describe the original executions. The release does not include the model weights needed to reproduce simulator runs or the original cached training features.

Use Python 3.11, NumPy, PyTorch, torchvision and the upstream environment dependencies. Put the [Roll-JEPA source root](https://github.com/teee000/Roll-JEPA/tree/511aa34d191219a7b58aa67f7926df131a60f659) containing models and utils, and the [H-JEPA source root](https://github.com/kevinghst/H-JEPA/tree/97054ecaff83e13839195ec4b92d74c08a0127c5) containing stable_worldmodel, on PYTHONPATH. The original CPU runs used PyTorch 2.7.1. Supply a directory with seed-8.pt, seed-9.pt and seed-10.pt. Each must contain the FourRoom policy state under model, with epoch 44 and step 9548. The LIBERO checkpoint has different inputs and outputs.

From the repository root, replace WEIGHTS with the directory containing those three files. Each collection command requires a new directory outside the checkout. Follow with the corresponding offline checker using the same inputs. Do not run Python with assertions disabled.

```sh
python3 study/fresh-doors/fresh_trial.py ../fresh-output WEIGHTS
python3 study/fresh-doors/fresh_verify.py ../fresh-output WEIGHTS
python3 study/steering-objective/signal-pilot/collect.py ../pilot-output WEIGHTS
python3 study/steering-objective/signal-pilot/verify_pairs.py ../pilot-output WEIGHTS
```

Keep the entire pilot panel on the training side of future splits. All three seeds share layouts. The fresh-layout panel has been evaluated and should not be counted as an unseen test for new designs.

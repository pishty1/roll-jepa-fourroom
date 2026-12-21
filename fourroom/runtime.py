"""Portable adapter for the frozen FourRoom experiments. External sources and weights required."""
import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
from stable_worldmodel.envs.four_room.env import FourRoomDistractorsEnv as Env, DOOR_ORDER
import model

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "study"
sys.path[:0] = [str(STUDY / name) for name in
                ("r0309/autonomous", "short-memory", "steering-objective")]
from navigator import Navigator, locate
from feedback import decide
import steering

ORIGIN = dict(top=56, bottom=168, left=56, right=168)


def positions(c):
    return {k: center + c["offsets"].get(k, 0) for k, center in ORIGIN.items()}


def read(path):
    return json.loads(path.read_text())


def save(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def journal(f, entry):
    f.write(json.dumps(entry, separators=(",", ":"), allow_nan=False) + "\n")
    f.flush()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(frame):
    return hashlib.sha256(frame.tobytes()).hexdigest()


def fingerprint(module):
    h = hashlib.sha256()
    for name, v in module.state_dict().items():
        h.update(name.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def load(weights, seed):
    net = model.build(False)
    state = torch.load(weights / f"seed-{seed}.pt", map_location="cpu", weights_only=True)
    if state["epoch"] != 44 or state["step"] != 9548:
        raise ValueError("Expected FourRoom epoch 44 at update 9548")
    net.load_state_dict(state["model"], strict=True)
    return net.eval().requires_grad_(False)


def camera(image):
    return torch.from_numpy(image[None]).permute(0, 3, 1, 2)[:, None]


def encode(net, image):
    return net.encode(camera(image))


def predict(net, frame, target):
    plan = model.actions(net, camera(frame), target)[0].numpy()
    assert plan.shape == (9, 2) and np.isfinite(plan).all() and abs(plan).max() <= 1
    return plan


def manifest(folder, weights, limit):
    files = [*folder.glob("*.py"), folder / "cases.json", *Path(__file__).parent.glob("*.py"),
             ROOT / "fourroom/config.json", ROOT / "fourroom/bounds.json",
             STUDY / "r0309/autonomous/navigator.py", STUDY / "short-memory/feedback.py",
             STUDY / "steering-objective/steering.py"]
    return dict(files={str(f.relative_to(ROOT)):sha(f) for f in files},
                weights={str(i):sha(weights / f"seed-{i}.pt") for i in (8,9,10)},
                seeds=[8,9,10], panel=read(folder / "cases.json"), epoch=44, moves=210,
                max_commands=limit, attempts=1, torch=str(torch.__version__),
                numpy=str(np.__version__), device="cpu", arms=["auto","steer"] if limit==50400 else ["B","A"])


def setup(c):
    doors=positions(c)
    env=Env(agent_speed=2.5,agent_radius=3.5,wall_thickness=10,door_size=[16]*4,door_positions=doors,
        close_door_prob=.5,num_distractors=1,distractor_speed=2.5,distractor_policy='explore')
    env.reset(seed=c['reset'],options=dict(state=c['start'],target_state=c['goal'],distractor_xy=[c['blue']]))
    env._set_closed_door_idx(DOOR_ORDER.index(c['closed']) if c['closed'] else -1)
    assert env.agent_position.tolist()==c['start'] and env.target_position.tolist()==c['goal']
    assert env.closed_door==c['closed'] and env.door_positions==doors and env.distractor_positions.tolist()==[c['blue']]
    assert env.terminate_on_goal and not env.retarget_on_goal
    other=copy.deepcopy(env)
    other._set_distractor_positions([c['target_blue']])
    goal=other._render_frame(agent_pos=other.target_position).permute(1,2,0).numpy()
    return env,goal

def replay(c,cmd):
    pos=[np.asarray(c['start'],dtype='f')]
    touched=[]
    door=positions(c)
    for step in np.asarray(cmd,dtype='f'):
        prev=pos[-1];want=prev+np.float32(2.5)*step.clip(-1,1)
        q=want.clip(17.5,206.5)
        for j,names in enumerate([('top','bottom'),('left','right')]):
            if any(k!=c['closed'] and abs(float(q[1-j])-door[k])<=17.75 for k in names):continue
            if prev[j]<112 and q[j]>103.5:q[j]=103
            if prev[j]>=112 and q[j]<120.5:q[j]=121
        touched.append(bool((q!=want).any()));pos.append(q)
    return np.array(pos),np.array(touched)

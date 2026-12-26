"""The one command of Track A runs every step, and each step after the steps that write its inputs."""

import importlib
import pkgutil

from track_a_data import code
from track_a_data.code import run_all


NEEDS = {
    "quality": ["exclusions"],
    "delivery": ["dictionary", "exclusions", "quality"],
    "stress": ["effects"],
    "numbers": ["dictionary", "quality", "effects", "stress", "run_info"],
    "figures": ["dictionary", "exclusions", "quality", "strategy_summary", "effects", "stress", "numbers"],
    "report": ["figures", "numbers"],
    "slides": ["figures", "numbers"],
}


def test_every_step_runs_once_and_after_its_inputs(monkeypatch):
    order, steps = [], {"run_info"}
    for module_info in pkgutil.iter_modules(code.__path__):
        module = importlib.import_module(f"{code.__name__}.{module_info.name}")
        if hasattr(module, "main") and module is not run_all:
            steps.add(module_info.name)
            monkeypatch.setattr(module, "main", lambda *_, name=module_info.name, **__: order.append(name))
    monkeypatch.setattr(run_all, "write_run_info", lambda *_: order.append("run_info"))
    run_all.main()
    assert sorted(order) == sorted(steps)
    for step, inputs in NEEDS.items():
        for name in inputs:
            assert order.index(name) < order.index(step), f"{step} needs {name}"


def test_only_the_fresh_option_repeats_finished_runs(monkeypatch):
    options = {}
    for module_info in pkgutil.iter_modules(code.__path__):
        module = importlib.import_module(f"{code.__name__}.{module_info.name}")
        if hasattr(module, "main") and module is not run_all:
            monkeypatch.setattr(module, "main", lambda *args, name=module_info.name: options.update({name: args}))
    monkeypatch.setattr(run_all, "write_run_info", lambda *_: None)
    run_all.main()
    assert not any(any(args) for args in options.values())
    run_all.main(fresh=True)
    assert {name for name, args in options.items() if any(args)} == {"effects", "stress", "delivery"}

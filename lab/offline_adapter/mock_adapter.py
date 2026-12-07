"""WAM-EXEC-001A: pure integer mock, not inference, control or scientific evaluation."""
class MockError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(ok, code):
    if not ok:
        raise MockError(code)

def execute(stimulus, protocol):
    """Only invoked with the exact selected local fixture protocol. No I/O, clocks, RNG or plugins."""
    need(type(stimulus) is dict and set(stimulus) == {"scenario", "seed", "values"}, "MOCK_STIMULUS_SHAPE")
    case, seed, values = stimulus["scenario"], stimulus["seed"], stimulus["values"]
    need(type(case) is str and case in protocol["cases"], "MOCK_SCENARIO_UNKNOWN")
    need(type(seed) is int and protocol["seed_min"] <= seed <= protocol["seed_max"], "MOCK_SEED_INVALID")
    need(type(values) is list and len(values) == protocol["input_count"] and
         all(type(x) is int and protocol["value_min"] <= x <= protocol["value_max"] for x in values),
         "MOCK_VALUES_INVALID")
    script = protocol["cases"][case]
    # Pure arithmetic only on invented integers. Non-completed scenarios are explicitly scripted.
    # No actual timeout, failure, resource observation, model weights, prediction or robot command.
    checksum = ((seed + sum((i + 1) * x for i, x in enumerate(values))) % protocol["modulus"]
                if script["outcome"] == "completed" else None)
    return {"scenario": case, "outcome": script["outcome"], "outcome_detail": script["detail"],
            "steps_completed": script["steps"], "checksum": checksum}

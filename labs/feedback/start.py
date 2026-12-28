"""Complete this function. Only the delayed report is available to the decision maker."""
from dataclasses import dataclass

@dataclass
class Controller:
    target: int = 800
    rising: int = 0
    quiet: int = 0
    missing: int = 0

    def step(self, report, pending_bits):
        return self.target, "todo"

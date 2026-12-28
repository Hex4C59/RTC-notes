"""Exercise policy only. Neither a production estimator nor WebRTC's GCC."""
from dataclasses import dataclass

@dataclass
class Controller:
    target: int = 800
    rising: int = 0
    quiet: int = 0
    missing: int = 0

    def step(self, report, pending_bits):
        if report is None:
            self.missing += 1
            self.rising = self.quiet = 0
            if self.missing >= 4:
                self.target = min(self.target,400)
                return self.target, "stale"
            return self.target, "wait"
        self.missing = 0
        if report.change_ms >= 10:
            self.rising += 1
            self.quiet = 0
            if self.rising >= 2:
                self.rising = 0
                limit = max(320,report.arrived_kbps*4//5)
                self.target = min(self.target,limit)
                return self.target,"cut"
            return self.target,"rising"
        self.rising = 0
        if report.limited:
            self.quiet = 0
            return self.target,"source"
        if not pending_bits and report.wait_ms <= 15 and report.change_ms <= 0:
            self.quiet += 1
            if self.quiet >= 3:
                self.quiet = 0
                self.target = min(800,self.target+40)
                return self.target,"try"
        else:
            self.quiet = 0
        return self.target,"hold"

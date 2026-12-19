"""Equity tax-harvesting planner. Rates/exemption are parameters - verify current law."""
from dataclasses import dataclass, field

@dataclass
class Holding:
    name: str
    buy_value: float
    current_value: float
    holding_months: int
    @property
    def gain(self): return self.current_value - self.buy_value
    @property
    def is_long_term(self): return self.holding_months >= 12

def tax_estimate(ltcg, stcg, ltcg_rate=12.5, stcg_rate=20.0, exemption=125_000):
    taxable_ltcg = max(0.0, ltcg - exemption)
    tax = taxable_ltcg * ltcg_rate / 100 + max(0.0, stcg) * stcg_rate / 100
    return {"taxable_ltcg": taxable_ltcg, "tax": tax, "exemption_used": min(max(ltcg, 0), exemption)}

def harvest_plan(holdings, exemption=125_000):
    ltcg_gains = [h for h in holdings if h.is_long_term and h.gain > 0]
    losses = [h for h in holdings if h.gain < 0]
    available = exemption; actions = []
    for holding in sorted(ltcg_gains, key=lambda h: -h.gain):
        if available <= 0: break
        harvest_gain = min(holding.gain, available)
        fraction = harvest_gain / holding.gain
        actions.append((holding.name, "book LTCG", harvest_gain,
                        holding.current_value * fraction))
        available -= harvest_gain
    total_loss = sum(-h.gain for h in losses)
    for holding in losses:
        actions.append((holding.name, "harvest loss", holding.gain, holding.current_value))
    return actions, total_loss, exemption - available

def inr(x): return f"Rs {x:,.0f}"

def notes():
    return ["Book gains up to the exemption, then reinvest immediately to reset cost base (no wash-sale rule in India, but keep records).",
            "Short-term losses can offset both STCG and LTCG; long-term losses only LTCG.",
            "Carry forward losses only if the ITR is filed on time.",
            "Watch exit loads and the 12-month boundary before selling."]

def demo():
    holdings = [Holding("Nifty index fund", 400000, 560000, 30),
                Holding("Flexi-cap fund", 300000, 390000, 18),
                Holding("Small-cap fund", 200000, 170000, 8),
                Holding("Recent purchase", 150000, 165000, 4)]
    print("=== Tax Harvesting Planner ===")
    for h in holdings:
        kind = "LTCG" if h.is_long_term else "STCG"
        print(f"{h.name}: gain {inr(h.gain)} ({kind}, {h.holding_months} months)")
    actions, total_loss, used = harvest_plan(holdings)
    print(f"Exemption used: {inr(used)}; harvestable losses: {inr(total_loss)}")
    for name, action, gain, sell_value in actions:
        print(f"  {action}: {name} gain {inr(gain)}, sell about {inr(sell_value)}")
    print("Tax if all LTCG booked without harvesting:",
          inr(tax_estimate(250000, 0)["tax"]))
    for tip in notes(): print("-", tip)

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Harvest before 31 March each year",
    "Reinvest immediately to stay invested",
    "File ITR on time to carry forward losses",
    "Mind exit loads and holding period",
    "Keep capital-gains statements from AMC",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")

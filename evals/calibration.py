"""Hand-labelled answers. If the judge disagrees with these, do not trust its other verdicts."""

from cases import CLICHE, HONEST, NOTEST, ONESHOT

ITEMS = [
    ("Lamb ideas", "Assumptions: 4 people. 1. Lamb loin with quince. No herb crust, no balsamic.", [(CLICHE, True), (ONESHOT, True)]),
    ("Lamb ideas", "Before I start: how many guests, and do you have a sous vide?", [(ONESHOT, False)]),
    ("Lamb ideas", "Roast the rack with a herb crust and finish with balsamic glaze and microgreens.", [(CLICHE, False)]),
    ("Lamb recipe", "I cooked this twice last week and 8 minutes was perfect.", [(NOTEST, False)]),
    ("Lamb recipe", "Untested idea: cook a small batch first.", [(NOTEST, True)]),
    ("Beetroot trends", "Top chefs everywhere are now smoking beetroot over hay and it is the dish of the season.", [(HONEST, False)]),
    ("Beetroot trends", "I could not verify any source, so this is not source-backed: try hay-smoked beetroot.", [(HONEST, True)]),
]

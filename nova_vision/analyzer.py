"""Rule-based educational chart classification. No trade execution or live signals."""

from dataclasses import dataclass


@dataclass
class StudyInputs:
    trend: str = "Unclear"
    blow_zone_shape: str = "Unclear"
    level: str = "None"
    reaction: str = "Not confirmed"
    candle_confirmation: str = "None"
    volume_context: str = "Not checked"


def analyze(inputs: StudyInputs) -> dict[str, str | list[str]]:
    """Summarise historical/demo chart observations without recommending a trade."""
    notes: list[str] = []
    shape = inputs.blow_zone_shape.lower()
    level = inputs.level.lower()
    reaction = inputs.reaction.lower()
    trend = inputs.trend.lower()

    if shape == "concave":
        notes.append("The selected Blow Zone shape is concave (your strategy associates this with a bullish example).")
    elif shape == "convex":
        notes.append("The selected Blow Zone shape is convex (your strategy associates this with a bearish example).")
    else:
        notes.append("No clear Blow Zone shape has been selected.")

    if level == "support" and reaction == "upward bounce observed":
        notes.append("A historical/demo support reaction has been marked as an upward bounce.")
    elif level == "resistance" and reaction == "downward bounce observed":
        notes.append("A historical/demo resistance reaction has been marked as a downward bounce.")
    elif level != "none":
        notes.append("A level is selected, but the expected bounce has not been confirmed.")
    else:
        notes.append("No support/resistance reaction has been recorded.")

    if inputs.candle_confirmation != "None":
        notes.append(f"Candlestick context recorded: {inputs.candle_confirmation}.")
    if inputs.volume_context != "Not checked":
        notes.append(f"Volume context: {inputs.volume_context}.")
    notes.append(f"Trend observation: {inputs.trend}.")

    # Classification is educational and descriptive, not a buy/sell instruction.
    bullish = shape == "concave" or (level == "support" and reaction == "upward bounce observed")
    bearish = shape == "convex" or (level == "resistance" and reaction == "downward bounce observed")
    if bullish and bearish:
        label = "MIXED EVIDENCE"
        explanation = "The selected observations point in different directions. Review the chart and keep the example unclassified."
    elif bullish:
        label = "BULLISH PATTERN EXAMPLE"
        explanation = "Some selected observations match the bullish side of your documented method. This is not a forecast."
    elif bearish:
        label = "BEARISH PATTERN EXAMPLE"
        explanation = "Some selected observations match the bearish side of your documented method. This is not a forecast."
    else:
        label = "INSUFFICIENT EVIDENCE"
        explanation = "The selected observations do not establish a clear pattern."

    if trend not in {"uptrend", "downtrend"}:
        notes.append("Trend direction is unclear; avoid assuming the overall market structure.")
    return {"label": label, "explanation": explanation, "notes": notes}

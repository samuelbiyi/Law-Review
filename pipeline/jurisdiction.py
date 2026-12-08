"""Infer jurisdiction from a title. Acts and Decrees are federal; Laws and Edicts are state instruments."""
import re
STATES = ["Abia","Adamawa","Akwa Ibom","Anambra","Bauchi","Bayelsa","Benue","Borno","Cross River","Delta","Ebonyi","Edo","Ekiti","Enugu","Gombe","Imo","Jigawa","Kaduna","Kano","Katsina","Kebbi","Kogi","Kwara","Lagos","Nasarawa","Niger","Ogun","Ondo","Osun","Oyo","Plateau","Rivers","Sokoto","Taraba","Yobe","Zamfara"]


def jurisdiction(title):
    for s in STATES:
        if re.search(rf"\b{s}\s+State\b", title, re.I):
            return s
    if re.search(r"Federal Capital Territory|\bFCT\b", title):
        return "Federal Capital Territory"
    if re.search(r"\b(Law|Edict)\b", title) and not re.search(r"\b(Act|Decree)\b", title):
        return "State (not identified)"
    return "Federal"

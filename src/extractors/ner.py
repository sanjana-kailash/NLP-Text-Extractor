import os
from typing import Dict, List
import spacy


class SpacyExtractor:
    def __init__(self) -> None:
        model_name = os.getenv("SPACY_MODEL", "en_core_web_sm")
        self.nlp = spacy.load(model_name)

    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        doc = self.nlp(text)
        entities = {
            "persons": set(),
            "organizations": set(),
            "locations": set(),
            "dates": set(),
        }

        for ent in doc.ents:
            if ent.label_ == "PERSON":
                entities["persons"].add(ent.text)
            elif ent.label_ == "ORG":
                entities["organizations"].add(ent.text)
            elif ent.label_ in {"GPE", "LOC"}:
                entities["locations"].add(ent.text)
            elif ent.label_ == "DATE":
                entities["dates"].add(ent.text)

        return {key: sorted(list(value)) for key, value in entities.items()}

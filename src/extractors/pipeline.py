from typing import Dict, List
from src.extractors.preprocess import preprocess_text
from src.extractors.rule_based import extract_rule_based_fields
from src.extractors.ner import SpacyExtractor


class ExtractionPipeline:
    def __init__(self) -> None:
        self.ner_extractor = SpacyExtractor()

    def run(self, text: str) -> Dict[str, object]:
        cleaned_text = preprocess_text(text)
        ner_entities = self.ner_extractor.extract_entities(cleaned_text)
        rule_entities = extract_rule_based_fields(cleaned_text)

        entities = {
            **ner_entities,
            **rule_entities,
        }

        confidence = self._confidence_scores(entities)

        return {
            "cleaned_text": cleaned_text,
            "entities": entities,
            "confidence": confidence,
        }

    def run_batch(self, texts: List[str]) -> List[Dict[str, object]]:
        return [self.run(text) for text in texts]

    @staticmethod
    def _confidence_scores(entities: Dict[str, List[str]]) -> Dict[str, float]:
        scores = {}
        for key, values in entities.items():
            if len(values) == 0:
                scores[key] = 0.0
            elif len(values) <= 2:
                scores[key] = 0.8
            else:
                scores[key] = 0.9
        return scores

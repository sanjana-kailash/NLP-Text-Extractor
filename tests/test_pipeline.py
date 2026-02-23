from src.extractors.pipeline import ExtractionPipeline


def test_pipeline_extracts_rule_based_entities():
    pipeline = ExtractionPipeline()
    text = "Contact john.doe@example.com or +1 415-555-1234. Budget is $12,500."

    result = pipeline.run(text)

    assert "john.doe@example.com" in result["entities"]["emails"]
    assert any("415" in phone for phone in result["entities"]["phones"])
    assert "$12,500" in result["entities"]["money_amounts"]

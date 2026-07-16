"""Unit tests for evaluator, metrics, and hallucination detection."""
import pytest
from src.core.metrics import exact_match, token_overlap_f1, compute_metrics


def test_exact_match_positive():
    assert exact_match("Paris", "paris") == 1.0


def test_exact_match_negative():
    assert exact_match("London", "Paris") == 0.0


def test_token_f1_partial():
    score = token_overlap_f1("the cat sat on the mat", "the cat sat")
    assert 0.5 < score < 1.0


def test_compute_metrics_returns_all_keys():
    result = compute_metrics("hello world", "hello there")
    assert "exact_match" in result
    assert "token_f1" in result
    assert "seq_similarity" in result


@pytest.mark.asyncio
async def test_evaluate_batch_mock():
    from unittest.mock import patch, AsyncMock
    with patch("src.core.evaluator.run_inference", new_callable=AsyncMock) as mock_inf:
        mock_inf.return_value = {"output": "Paris", "model": "gpt-4o-mini",
                                  "latency_ms": 100.0, "prompt_tokens": 10, "completion_tokens": 5}
        from src.core.evaluator import evaluate_batch
        dataset = [{"input": "Capital of France?", "expected_output": "Paris"}]
        results = await evaluate_batch(dataset, "Answer: {input}")
    assert len(results) == 1
    assert results[0]["output"] == "Paris"

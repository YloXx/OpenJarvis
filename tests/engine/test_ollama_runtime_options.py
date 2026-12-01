"""Tests for Ollama runtime option wiring (num_ctx / num_gpu / num_thread)."""

from __future__ import annotations

import pytest

from openjarvis.engine.ollama import _ollama_request_options


def test_with_explicit_runtime_kwargs() -> None:
    opts = _ollama_request_options(
        temperature=0.5,
        max_tokens=512,
        kwargs={"num_ctx": 64000, "num_gpu": 12},
    )
    assert opts["num_ctx"] == 64000
    assert opts["num_gpu"] == 12


def test_default_num_ctx_when_omitted(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.setenv("JARVIS_NUM_CTX", "24576")
    opts = _ollama_request_options(
        temperature=0.7,
        max_tokens=1024,
        kwargs={},
    )
    assert opts["num_ctx"] == 24576
    assert "num_gpu" not in opts


def test_num_thread_left_to_ollama_by_default(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.delenv("JARVIS_NUM_THREAD", raising=False)
    opts = _ollama_request_options(temperature=0.7, max_tokens=64, kwargs={})
    assert "num_thread" not in opts


def test_num_thread_from_env(monkeypatch) -> None:  # noqa: ANN001
    # Docker Desktop on Apple Silicon: Ollama defaults to one thread per vCPU,
    # which puts llama.cpp threads on efficiency cores and slows generation
    # by two orders of magnitude. The installer sets the performance-core
    # count here so every request carries it.
    monkeypatch.setenv("JARVIS_NUM_THREAD", "10")
    opts = _ollama_request_options(temperature=0.7, max_tokens=64, kwargs={})
    assert opts["num_thread"] == 10


def test_explicit_num_thread_kwarg_wins(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.setenv("JARVIS_NUM_THREAD", "10")
    opts = _ollama_request_options(
        temperature=0.7, max_tokens=64, kwargs={"num_thread": 4}
    )
    assert opts["num_thread"] == 4


@pytest.mark.parametrize("value", ["", "0", "-2", "many"])
def test_invalid_num_thread_is_ignored(monkeypatch, value) -> None:  # noqa: ANN001
    monkeypatch.setenv("JARVIS_NUM_THREAD", value)
    opts = _ollama_request_options(temperature=0.7, max_tokens=64, kwargs={})
    assert "num_thread" not in opts

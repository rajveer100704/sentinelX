from sentinelx.core.strategies import select_model

def test_select_model_gpt4():
    assert select_model("Write python code for a server") == "gpt-4"

def test_select_model_mistral():
    assert select_model("hello") == "mistral-local"

def test_select_model_gpt35():
    assert select_model("Explain the concept of quantum physics in very simple terms for a child") == "gpt-3.5"

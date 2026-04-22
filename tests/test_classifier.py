import pytest
from ml.classifier import IntentClassifier
from ml.router import Router

@pytest.fixture(scope="module")
def classifier():
    clf = IntentClassifier()
    clf.train() # Train once for tests
    return clf

def test_classifier_predict_greeting(classifier):
    intent, confidence = classifier.predict("hey there how are you")
    assert intent == "greeting"
    assert confidence > 0.5

def test_classifier_predict_grammar(classifier):
    intent, confidence = classifier.predict("can you correct my sentence?")
    assert intent == "grammar_check"
    assert confidence > 0.5

def test_router_high_confidence(classifier):
    # 'bye' is a simple intent and should have high confidence
    result = Router.route_input("goodbye")
    assert result["intent"] == "farewell"
    assert result["routed_to"] == "ml"

def test_router_low_confidence(classifier):
    # complex sentence should route to LLM
    result = Router.route_input("I was wondering if the structure of this paragraph is perfectly fine for academic writing")
    # Even if it predicts grammar_check or casual_chat, it should go to LLM because it's not a SIMPLE_INTENT 
    # OR confidence might be low. But actually, grammar_check is not in SIMPLE_INTENTS.
    # config.SIMPLE_INTENTS = ["greeting", "farewell", "help", "mode_switch"]
    assert result["routed_to"] == "llm"

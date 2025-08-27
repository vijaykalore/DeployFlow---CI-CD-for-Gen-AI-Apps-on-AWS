from app.core.langchain_app import LangChainApp

def test_generate_response():
    app = LangChainApp()
    out = app.generate_response("hello")
    assert "hello" in out

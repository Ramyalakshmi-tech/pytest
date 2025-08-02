import pytest
from _pytest.reports import TestReport
from _pytest._code.code import ExceptionChainRepr, ReprTraceback, ReprEntryNative, ReprFileLocation


def test_chained_exception_serialization():
    """Test that exception chain information is properly serialized for xdist."""
    # Create a mock exception chain representation
    chain = []
    
    # First exception in chain
    tb1 = ReprTraceback(
        reprentries=[ReprEntryNative(["ValueError: 11"])],
        extraline=None,
        style="long"
    )
    crash1 = ReprFileLocation("test.py", 80, "ValueError")
    
    # Second exception in chain
    tb2 = ReprTraceback(
        reprentries=[ReprEntryNative(["ValueError: 12"])],
        extraline=None,
        style="long"
    )
    crash2 = ReprFileLocation("test.py", 82, "ValueError")
    
    # Third exception in chain
    tb3 = ReprTraceback(
        reprentries=[ReprEntryNative(["ValueError: 13"])],
        extraline=None,
        style="long"
    )
    crash3 = ReprFileLocation("test.py", 84, "ValueError")
    
    # Create chain with proper descriptions
    chain = [
        (tb1, crash1, None),
        (tb2, crash2, "The above exception was the direct cause of the following exception:"),
        (tb3, crash3, "The above exception was the direct cause of the following exception:"),
    ]
    
    exception_repr = ExceptionChainRepr(chain)
    
    # Create a TestReport with the chain
    report = TestReport(
        nodeid="test_nodeid",
        location=("test.py", 84, "test_func"),
        keywords={"test": True},
        outcome="failed",
        longrepr=exception_repr,
        when="call",
        sections=[],
        duration=0,
    )
    
    # Serialize the report
    data = report._to_json()
    
    # Ensure the chain information is preserved in serialization
    assert "chain" in data["longrepr"]
    assert len(data["longrepr"]["chain"]) == 3
    
    # Deserialize the report
    deserialized = TestReport._from_json({"longrepr": data["longrepr"]})
    
    # Verify chain information is properly deserialized
    assert isinstance(deserialized["longrepr"], ExceptionChainRepr)
    assert len(deserialized["longrepr"].chain) == 3
    assert deserialized["longrepr"].chain[1][2] == "The above exception was the direct cause of the following exception:"
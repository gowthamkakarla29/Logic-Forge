from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def assert_complete_success(response):
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["verification"]["all_equivalent"] is True
    assert data["verification"]["mismatches"] == []
    assert data["truth_table"]
    assert data["basic_circuit"]["nodes"]
    assert data["nand_circuit"]["nodes"]
    assert data["nor_circuit"]["nodes"]
    return data


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_expression_analysis_end_to_end():
    response = client.post(
        "/api/analyze",
        json={
            "type": "expression",
            "variables": ["A", "B", "C"],
            "expression": "A'B + AC",
        },
    )
    data = assert_complete_success(response)
    assert data["input_type"] == "expression"
    assert data["variables"] == ["A", "B", "C"]
    assert len(data["truth_table"]) == 8
    assert {n["type"] for n in data["nand_circuit"]["nodes"]} <= {"INPUT", "NAND", "OUTPUT"}
    assert {n["type"] for n in data["nor_circuit"]["nodes"]} <= {"INPUT", "NOR", "OUTPUT"}


def test_expression_can_infer_variables():
    response = client.post(
        "/api/analyze",
        json={"type": "expression", "expression": "A+B"},
    )
    data = assert_complete_success(response)
    assert data["variables"] == ["A", "B"]
    assert len(data["truth_table"]) == 4


def test_minterm_analysis_end_to_end():
    response = client.post(
        "/api/analyze",
        json={
            "type": "minterms",
            "variables": ["A", "B", "C"],
            "minterms": [1, 3, 5, 7],
            "dont_cares": [],
        },
    )
    data = assert_complete_success(response)
    assert data["simplified_expression"] == "C"


def test_maxterm_analysis_end_to_end():
    response = client.post(
        "/api/analyze",
        json={
            "type": "maxterms",
            "variables": ["A", "B", "C"],
            "maxterms": [0, 2, 4, 6],
        },
    )
    data = assert_complete_success(response)
    assert data["simplified_expression"] == "C"


def test_truth_table_analysis_end_to_end():
    rows = [
        {"inputs": [0, 0], "output": 0},
        {"inputs": [0, 1], "output": 1},
        {"inputs": [1, 0], "output": 1},
        {"inputs": [1, 1], "output": 0},
    ]
    response = client.post(
        "/api/analyze",
        json={"type": "truth_table", "variables": ["A", "B"], "rows": rows},
    )
    data = assert_complete_success(response)
    assert len(data["truth_table"]) == 4


def test_invalid_expression_returns_structured_error():
    response = client.post(
        "/api/analyze",
        json={"type": "expression", "variables": ["A"], "expression": "A+"},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "PARSE_ERROR"


def test_invalid_minterm_returns_structured_error():
    response = client.post(
        "/api/analyze",
        json={
            "type": "minterms",
            "variables": ["A", "B", "C"],
            "minterms": [8],
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_MINTERM"


def test_too_many_variables_returns_structured_error():
    response = client.post(
        "/api/analyze",
        json={
            "type": "minterms",
            "variables": ["A", "B", "C", "D", "E", "F", "G"],
            "minterms": [0],
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "TOO_MANY_VARIABLES"


def test_bad_request_shape_returns_validation_envelope():
    response = client.post("/api/analyze", json={"type": "minterms"})
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["details"]


def test_extra_fields_are_rejected():
    response = client.post(
        "/api/analyze",
        json={"type": "expression", "expression": "A", "surprise": 123},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_constant_zero_and_one_through_api():
    zero = client.post(
        "/api/analyze",
        json={"type": "minterms", "variables": ["A"], "minterms": []},
    )
    one = client.post(
        "/api/analyze",
        json={"type": "maxterms", "variables": ["A"], "maxterms": []},
    )
    zero_data = assert_complete_success(zero)
    one_data = assert_complete_success(one)
    assert zero_data["simplified_expression"] == "0"
    assert one_data["simplified_expression"] == "1"

"""Contract tests for CortexMux's supported JSON Schema subset."""

import pytest

from cortexmux.core.json_schema import validate_json_schema, validate_json_schema_definition


@pytest.mark.parametrize(
    "schema, message",
    [
        ({"properties": []}, "properties must be an object"),
        ({"$defs": {"bad": False}}, r"\$defs values must be schemas"),
        ({"items": []}, "items must be a schema"),
        ({"additionalProperties": 0}, "additionalProperties must be boolean or a schema"),
        ({"allOf": []}, "allOf must be a non-empty array"),
        ({"anyOf": [True]}, "anyOf values must be schemas"),
        ({"not": True}, "not must be a schema"),
        ({"items": {"multipleOf": 2}}, "Unsupported JSON Schema keyword: multipleOf"),
    ],
)
def test_rejects_malformed_definitions(schema, message):
    with pytest.raises(ValueError, match=message):
        validate_json_schema_definition(schema)


def test_local_reference_preserves_nested_error_path():
    schema = {
        "$defs": {"ratio/~": {"type": "number", "exclusiveMinimum": 0}},
        "properties": {"ratios": {"items": {"$ref": "#/$defs/ratio~1~0"}}},
    }
    validate_json_schema({"ratios": [0.5]}, schema)
    with pytest.raises(ValueError, match=r"\$\.ratios\[1\] violates exclusiveMinimum"):
        validate_json_schema({"ratios": [0.5, 0]}, schema)


@pytest.mark.parametrize(
    "reference, message",
    [
        (12, r"\$ref must be a string"),
        ("https://example.invalid/schema", r"Only local \$defs"),
        ("#/$defs/missing", "Unresolved JSON Schema reference"),
    ],
)
def test_rejects_invalid_references(reference, message):
    with pytest.raises(ValueError, match=message):
        validate_json_schema(1, {"$ref": reference})


@pytest.mark.parametrize(
    "schema, valid, invalid, message",
    [
        ({"minimum": 1, "maximum": 2}, 1, 0, "violates minimum"),
        ({"minimum": 1, "maximum": 2}, 2, 3, "violates maximum"),
        ({"exclusiveMaximum": 2}, 1.9, 2, "violates exclusiveMaximum"),
        ({"minLength": 2, "maxLength": 2}, "é猫", "é", "violates minLength"),
        ({"minLength": 2, "maxLength": 2}, "é猫", "é猫a", "violates maxLength"),
        ({"pattern": "^[A-Z]+$"}, "ABC", "ABC1", "required pattern"),
        ({"minItems": 1, "maxItems": 1}, [None], [], "violates minItems"),
        ({"minItems": 1, "maxItems": 1}, [None], [None, None], "violates maxItems"),
        ({"minProperties": 1}, {"x": None}, {}, "violates minProperties"),
        ({"maxProperties": 0}, {}, {"x": None}, "violates maxProperties"),
        ({"additionalProperties": False}, {}, {"extra": 1}, "unsupported properties"),
        (
            {"additionalProperties": {"type": "string"}},
            {"extra": ""},
            {"extra": 1},
            r"\$\.extra must be string",
        ),
        ({"required": ["x"]}, {"x": None}, {}, r"\$\.x is required"),
        ({"type": ["null", "string"]}, None, True, "must be null or string"),
        ({"allOf": [{"type": "integer"}, {"minimum": 1}]}, 1, 0, "violates minimum"),
        ({"anyOf": [{"const": "ok"}, {"type": "null"}]}, None, False, "at least one anyOf"),
        ({"oneOf": [{"type": "integer"}, {"minimum": 1}]}, 0, 1, "exactly one oneOf"),
        ({"not": {"enum": ["blocked"]}}, "ok", "blocked", "excluded schema"),
        ({"enum": [{"x": [1]}]}, {"x": [1.0]}, {"x": [True]}, "allowed values"),
        ({"uniqueItems": True}, [[True], [1]], [[1], [1.0]], "unique items"),
    ],
)
def test_value_constraints(schema, valid, invalid, message):
    validate_json_schema(valid, schema)
    with pytest.raises(ValueError, match=message):
        validate_json_schema(invalid, schema)


@pytest.mark.parametrize(
    "schema, value, message",
    [
        ({"enum": "abc"}, "a", "enum must be an array"),
        ({"type": []}, None, "type array must contain strings"),
        ({"type": 1}, None, "type must be a string"),
        ({"type": "decimal"}, 1, "Unsupported JSON Schema type"),
        ({"required": [1]}, {}, "required must be an array of strings"),
        ({"pattern": 42}, "", "pattern must be a string"),
        ({"minimum": True}, 1, "minimum must be numeric"),
        ({"minItems": False}, [], "minItems must be an integer"),
        ({"maxLength": 1.5}, "", "maxLength must be an integer"),
    ],
)
def test_rejects_invalid_constraint_values(schema, value, message):
    with pytest.raises(ValueError, match=message):
        validate_json_schema(value, schema)

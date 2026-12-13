"""Boundary and error cases for deterministic Decimal claim verification."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from cortexmux.providers.data.math_verification import MathVerifier
from cortexmux.schemas.calculations import (
    CalculationClaim,
    CalculationOperand,
    MathOperation,
    VerificationStatus,
)


def literal_claim(operation, operands, expected, *, digits=None):
    return CalculationClaim(
        label="Test calculation",
        operation=MathOperation(operation),
        operands=[CalculationOperand(literal=Decimal(operand)) for operand in operands],
        claimed_result=Decimal(expected),
        rounding_digits=digits,
    )


@pytest.mark.parametrize(
    "operation, operands, expected, digits",
    [
        ("sum", ["0.1", "0.2"], "0.3", None),
        ("subtract", ["0.1", "0.3"], "-0.2", None),
        ("product", ["-0.1", "0.2", "3"], "-0.06", None),
        ("mean", ["-2", "0", "1"], "-0.333333333333", 12),
        ("minimum", ["2", "-0.1", "0"], "-0.1", None),
        ("maximum", ["-2", "-0.1", "-3"], "-0.1", None),
        ("divide", ["-5", "2"], "-3", 0),
        ("percentage", ["1", "32"], "3.13", 2),
        ("percentage_change", ["-80", "-100"], "20", None),
    ],
)
def test_whitelisted_operations_with_exact_tolerance(operation, operands, expected, digits):
    verifier = MathVerifier(absolute_tolerance=Decimal(0), relative_tolerance=Decimal(0))
    claim = literal_claim(operation, operands, expected, digits=digits)
    result = verifier.verify(claim, {})
    assert result.status is VerificationStatus.VERIFIED
    assert result.expected_result == Decimal(expected)
    assert result.absolute_error == Decimal(0)


@pytest.mark.parametrize(
    "expected, claimed, tolerance, status",
    [
        ("0", "0.001", "0.001", VerificationStatus.VERIFIED),
        ("0", "0.00101", "0.001", VerificationStatus.INCORRECT),
        ("-100", "-100.01", "0.01", VerificationStatus.VERIFIED),
        ("-100", "-100.01001", "0.01", VerificationStatus.INCORRECT),
    ],
)
def test_absolute_and_relative_tolerance_boundaries(expected, claimed, tolerance, status):
    verifier = MathVerifier(
        absolute_tolerance=Decimal("0.001"), relative_tolerance=Decimal("0.0001")
    )
    result = verifier.verify(literal_claim("sum", [expected], claimed), {})
    assert result.tolerance == Decimal(tolerance)
    assert result.status is status


def test_resolves_escaped_pointer_through_list():
    claim = CalculationClaim(
        label="Escaped key",
        operation=MathOperation.SUM,
        operands=[CalculationOperand(source_path="/results/0/a~1b~0")],
        claimed_result=Decimal("0.1234567890123456789"),
    )
    result = MathVerifier().verify(claim, {"results": [{"a/b~": "0.1234567890123456789"}]})
    assert result.status is VerificationStatus.VERIFIED
    assert result.resolved_operands == [claim.claimed_result]


@pytest.mark.parametrize(
    "path, values, reason",
    [
        ("/results/nope", [1], "list index is invalid"),
        ("/results/0/missing", [{}], "source path does not exist"),
        ("/results/0/child", [1], "source path is not numeric"),
        ("/results/0", [True], "source path is not numeric"),
        ("/results/0", [None], "source path is not numeric"),
        ("/results/0", ["unknown"], "source path is not numeric"),
        ("/results/0", ["NaN"], "source path is not finite"),
        ("/results/0", [float("inf")], "source path is not finite"),
    ],
)
def test_unusable_pointer_values(path, values, reason):
    claim = CalculationClaim(
        label="Unusable source",
        operation=MathOperation.SUM,
        operands=[CalculationOperand(source_path=path)],
        claimed_result=Decimal(0),
    )
    result = MathVerifier().verify(claim, {"results": values})
    assert result.status is VerificationStatus.UNVERIFIABLE
    assert result.expected_result is None
    assert result.reason is not None and reason in result.reason


@pytest.mark.parametrize(
    "operation, operands",
    [
        ("divide", ["1", "0"]),
        ("divide", ["0", "0"]),
        ("percentage", ["1", "0"]),
        ("percentage_change", ["1", "0"]),
        ("subtract", ["1"]),
        ("divide", ["1", "2", "3"]),
    ],
)
def test_undefined_calculations(operation, operands):
    result = MathVerifier().verify(literal_claim(operation, operands, "0"), {})
    assert result.status is VerificationStatus.UNVERIFIABLE
    assert result.expected_result is None
    assert result.absolute_error is None


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"source_path": "/profile/rows", "literal": 1},
        {"source_path": "/private/value"},
        {"literal": "Infinity"},
    ],
)
def test_invalid_operands_fail_model_validation(fields):
    with pytest.raises(ValidationError):
        CalculationOperand.model_validate(fields)

"""Unit tests for crowd density calculations."""

import pytest
from engines.crowd.metrics import (
    classify_density,
    calculate_edge_density,
    calculate_zone_density,
    DensityLevel,
)


def test_classify_density():
    """Test density classification."""
    thresholds = {
        "moderate": 2.5,
        "high": 4.0,
        "critical": 5.0,
    }
    
    assert classify_density(1.0, thresholds) == DensityLevel.LOW
    assert classify_density(2.5, thresholds) == DensityLevel.MODERATE
    assert classify_density(4.0, thresholds) == DensityLevel.HIGH
    assert classify_density(5.5, thresholds) == DensityLevel.CRITICAL


def test_calculate_edge_density():
    """Test edge density calculation."""
    density = calculate_edge_density(population=100, length=50.0, width=5.0)
    assert density == 100 / (50.0 * 5.0)
    assert density == 0.4


def test_calculate_zone_density():
    """Test zone density calculation."""
    density = calculate_zone_density(population=1000, area=500.0)
    assert density == 1000 / 500.0
    assert density == 2.0


def test_zero_area_handling():
    """Test handling of zero area."""
    density = calculate_edge_density(population=100, length=0, width=5.0)
    assert density == 0.0
    
    density = calculate_zone_density(population=100, area=0)
    assert density == 0.0

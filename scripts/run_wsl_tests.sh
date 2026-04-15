#!/bin/bash
# Test runner for WSL environment

echo "==========================================="
echo "Comic Sorter - WSL Test Suite"
echo "==========================================="
echo ""

# Check Python version
echo "Python version:"
python3 --version
echo ""

# Run original test suite
echo "Running original test suite..."
python3 test_comic_sorter.py
ORIGINAL_RESULT=$?
echo ""

# Run extended test suite
echo "Running extended test suite..."
python3 test_comic_sorter_extended.py
EXTENDED_RESULT=$?
echo ""

# Summary
echo "==========================================="
echo "TEST RESULTS SUMMARY"
echo "==========================================="
if [ $ORIGINAL_RESULT -eq 0 ]; then
    echo "✓ Original test suite: PASSED"
else
    echo "✗ Original test suite: FAILED"
fi

if [ $EXTENDED_RESULT -eq 0 ]; then
    echo "✓ Extended test suite: PASSED"
else
    echo "✗ Extended test suite: FAILED"
fi
echo ""

# Overall result
if [ $ORIGINAL_RESULT -eq 0 ] && [ $EXTENDED_RESULT -eq 0 ]; then
    echo "✓ ALL TESTS PASSED"
    exit 0
else
    echo "✗ SOME TESTS FAILED"
    exit 1
fi

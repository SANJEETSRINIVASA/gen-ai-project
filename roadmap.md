# Refactoring Roadmap -- sample_repo

Generated from 8 findings, ranked by impact/effort ratio.

## 📋 Plan (balanced impact/effort)

### `src\orders.py:28-81` -- process_order
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'process_order' is 54 lines long (threshold 50)
- **scorer notes**: heuristic (offline): fan_in=1, commits=0, metric={'lines': 54, 'threshold': 50}

### `src\orders.py:12-17` -- legacy_discount_calc
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Test file exists but does not appear to reference 'legacy_discount_calc'
- **scorer notes**: heuristic (offline): fan_in=1, commits=0, metric={'has_test_file': True}

### `src\orders.py:20-25` -- apply_shipping_rules
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Test file exists but does not appear to reference 'apply_shipping_rules'
- **scorer notes**: heuristic (offline): fan_in=1, commits=0, metric={'has_test_file': True}

### `src\orders.py:12-17` -- legacy_discount_calc
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'legacy_discount_calc' is defined but never referenced elsewhere in the repo
- **scorer notes**: heuristic (offline): fan_in=1, commits=0, metric={'references': 0}

### `src\pricing.py:18-19` -- format_price
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'format_price' is defined but never referenced elsewhere in the repo
- **scorer notes**: heuristic (offline): fan_in=0, commits=0, metric={'references': 0}

## 🧹 Backlog (low ratio -- nice to have)

### `src\orders.py:28-81` -- process_order
- **type**: high_complexity
- **impact/effort**: 2/3 (ratio 0.67)
- **why**: 'process_order' has cyclomatic complexity 20 (threshold 10) [radon]
- **scorer notes**: heuristic (offline): fan_in=1, commits=0, metric={'complexity': 20, 'threshold': 10, 'source': 'radon'}

### `src\pricing.py:10-15` -- tier_discount
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'tier_discount'
- **scorer notes**: heuristic (offline): fan_in=0, commits=0, metric={'has_test_file': False}

### `src\pricing.py:18-19` -- format_price
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'format_price'
- **scorer notes**: heuristic (offline): fan_in=0, commits=0, metric={'has_test_file': False}

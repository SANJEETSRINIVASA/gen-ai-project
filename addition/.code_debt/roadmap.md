# Refactoring Roadmap -- addition

Generated from 74 findings, ranked by impact/effort ratio.

## Agents

Findings were routed to specialist agents:

| Agent | Findings handled | Verified (tests pass, not rejected) |
|-------|------------------|-------------------------------------|
| DocumentationAgent | 1 | 0 |

## 🔥 Do now (high impact / low effort)

### `src\decimal_add.py:19-19` -- magic_number
- **type**: magic_number
- **impact/effort**: 4/2 (ratio 2.00)
- **why**: Magic number 500 used inline; consider a named constant
- **scorer notes**: Magic number 500 has a higher impact due to its larger value, and replacing it with a named constant is a moderate effort.

## 📋 Plan (balanced impact/effort)

### `src\float_add.py:4-5` -- add_floats
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_floats' has no docstring
- **scorer notes**: Low impact due to low fan-in of 2, but high effort is not required as it's just a docstring addition.
- **handled by**: DocumentationAgent (finding type 'missing_docstring' is owned by DocumentationAgent)
- **proposed fix**: ⚠️ agent error: rate limit exhausted, stopping further fix attempts: Error code: 429 - {'error': {'message': 'Rate limit reached for model `llama-3.1-8b-instant` in organization `org_01ks0fz6kkf1qv47hjb5x5bsce` service tier `on_demand` on tokens per minute (TPM): Limit 6000, Used 4178, Requested 3614. Please try again in 17.92s. Need more tokens? Upgrade to Dev Tier today at https://console.groq.com/settings/billing', 'type': 'tokens', 'code': 'rate_limit_exceeded'}}

### `src\float_add.py:8-72` -- add_floats_with_rounding
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_floats_with_rounding' has no docstring
- **scorer notes**: Low impact due to low fan-in of 2, but high effort is not required as it's just a docstring addition.

### `src\float_add.py:75-79` -- legacy_float_sum
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'legacy_float_sum' has no docstring
- **scorer notes**: Low impact due to low fan-in of 2, but high effort is not required as it's just a docstring addition.

### `src\float_add.py:45-45` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.98 used inline; consider a named constant
- **scorer notes**: Magic number 0.98 has a low impact due to its small value, but replacing it with a named constant is a trivial effort.

### `src\float_add.py:50-50` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.99 used inline; consider a named constant
- **scorer notes**: Magic number 0.99 has a low impact due to its small value, but replacing it with a named constant is a trivial effort.

### `src\decimal_add.py:60-60` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 10 used inline; consider a named constant
- **scorer notes**: Magic number 10 has a low impact due to its small value, and replacing it with a named constant is a trivial effort.

### `src\int_add.py:7-8` -- add_ints
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_ints' has no docstring
- **scorer notes**: Low impact due to single fan-in, but still important for code readability; trivial effort to add a docstring.

### `src\int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_ints_with_overflow_check' has no docstring
- **scorer notes**: Low impact due to single fan-in, but still important for code readability; trivial effort to add a docstring.

### `src\int_add.py:20-20` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 32767 used inline; consider a named constant
- **scorer notes**: Magic number 32767 is used inline, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:20-20` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 65535 used inline; consider a named constant
- **scorer notes**: Magic number 65535 is used inline, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number -32768 used inline; consider a named constant
- **scorer notes**: Magic number -32768 is used inline, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\mixed_ops.py:62-63` -- unused_summary
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'unused_summary' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests\test_float_add.py:1-1` -- missing_docstring
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Module 'tests\test_float_add.py' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests\test_float_add.py:6-11` -- TestFloatAdd
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public class 'TestFloatAdd' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests\test_float_add.py:7-8` -- test_add_floats
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'test_add_floats' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests\test_float_add.py:10-11` -- test_add_floats_negative
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'test_add_floats_negative' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 3 used inline; consider a named constant
- **scorer notes**: Magic number 3 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\float_add.py:22-22` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 3 used inline; consider a named constant
- **scorer notes**: Magic number 3 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\float_add.py:28-28` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 0.5 used inline; consider a named constant
- **scorer notes**: Magic number 0.5 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\float_add.py:36-36` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 10 used inline; consider a named constant
- **scorer notes**: Magic number 10 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\float_add.py:43-43` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 0.95 used inline; consider a named constant
- **scorer notes**: Magic number 0.95 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\float_add.py:44-44` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 100 used inline; consider a named constant
- **scorer notes**: Magic number 100 used inline can cause issues, and replacing it with a named constant requires some effort.

### `src\decimal_add.py:5-6` -- add_decimals
- **type**: missing_docstring
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Public function 'add_decimals' has no docstring
- **scorer notes**: Missing docstring for function 'add_decimals' has a moderate impact due to the potential for confusion, and adding a docstring is a relatively low effort.

### `src\decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: missing_docstring
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Public function 'add_decimals_with_tax' has no docstring
- **scorer notes**: Missing docstring for function 'add_decimals_with_tax' has a moderate impact due to the potential for confusion, and adding a docstring is a relatively low effort.

### `src\decimal_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 100 used inline; consider a named constant
- **scorer notes**: Magic number 100 has a moderate impact due to its relatively large value, and replacing it with a named constant is a moderate effort.

### `src\int_add.py:3-3` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 31 used inline; consider a named constant
- **scorer notes**: Magic number 31 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\int_add.py:4-4` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 31 used inline; consider a named constant
- **scorer notes**: Magic number 31 used inline; consider a named constant for better readability and maintainability; moderate effort to replace, possibly duplicate of previous issue.

### `src\int_add.py:16-16` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 8 used inline; consider a named constant
- **scorer notes**: Magic number 8 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\int_add.py:17-17` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 127 used inline; consider a named constant
- **scorer notes**: Magic number 127 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\int_add.py:17-17` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 255 used inline; consider a named constant
- **scorer notes**: Magic number 255 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\int_add.py:18-18` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number -128 used inline; consider a named constant
- **scorer notes**: Magic number -128 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\int_add.py:19-19` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Magic number 16 used inline; consider a named constant
- **scorer notes**: Magic number 16 used inline; consider a named constant for better readability and maintainability; moderate effort to replace.

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: missing_docstring
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Public function 'process_transaction' has no docstring
- **scorer notes**: The public function 'process_transaction' has no docstring, which could lead to confusion and maintenance issues, especially with its relatively large size of 51 lines.

### `src\float_add.py:8-72` -- add_floats_with_rounding
- **type**: long_function
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: 'add_floats_with_rounding' is 65 lines long (threshold 50)
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:8-72` -- add_floats_with_rounding
- **type**: missing_tests
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Test file exists but does not appear to reference 'add_floats_with_rounding'
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:75-79` -- legacy_float_sum
- **type**: missing_tests
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Test file exists but does not appear to reference 'legacy_float_sum'
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:8-72` -- add_floats_with_rounding
- **type**: long_parameter_list
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Function 'add_floats_with_rounding' has 12 parameters (max 5)
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:75-79` -- legacy_float_sum
- **type**: dead_code
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: 'legacy_float_sum' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:42-42` -- magic_number
- **type**: magic_number
- **impact/effort**: 4/3 (ratio 1.33)
- **why**: Magic number 500 used inline; consider a named constant
- **scorer notes**: Magic number 500 used inline can cause significant issues, and replacing it with a named constant requires moderate effort.

### `src\float_add.py:8-72` -- add_floats_with_rounding
- **type**: high_complexity
- **impact/effort**: 4/3 (ratio 1.33)
- **why**: 'add_floats_with_rounding' has cyclomatic complexity 26 (threshold 10) [radon]
- **scorer notes**: impact 4 (fan-in 2 ≥ 2; complexity 26 > 20); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\float_add.py:61-61` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 0.01 used inline; consider a named constant
- **scorer notes**: Magic number 0.01 has a minimal impact due to its very small value, and replacing it with a named constant is a trivial effort.

### `src\float_add.py:63-63` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 0.02 used inline; consider a named constant
- **scorer notes**: Magic number 0.02 has a minimal impact due to its small value, and replacing it with a named constant is a trivial effort.

### `src\int_add.py:65-66` -- dead_int_formatter
- **type**: missing_docstring
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Public function 'dead_int_formatter' has no docstring
- **scorer notes**: Dead code, so minimal impact; still, trivial effort to add a docstring or remove the dead code.

### `src\int_add.py:22-22` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 32 used inline; consider a named constant
- **scorer notes**: Magic number 32 is used inline, but its low value and low fan-in of 1 suggest a low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:23-23` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 32 used inline; consider a named constant
- **scorer notes**: Magic number 32 is used inline again, but its low value and low fan-in of 1 suggest a low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:25-25` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 64 used inline; consider a named constant
- **scorer notes**: Magic number 64 is used inline, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:26-26` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 63 used inline; consider a named constant
- **scorer notes**: Magic number 63 is used inline, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:26-26` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 64 used inline; consider a named constant
- **scorer notes**: Magic number 64 is used inline again, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\int_add.py:27-27` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 63 used inline; consider a named constant
- **scorer notes**: Magic number 63 is used inline again, but its low fan-in of 1 and lack of commit history suggest a relatively low-impact issue that can be easily fixed with a named constant.

### `src\decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: high_complexity
- **impact/effort**: 3/3 (ratio 1.00)
- **why**: 'add_decimals_with_tax' has cyclomatic complexity 21 (threshold 10) [radon]
- **scorer notes**: impact 3 (complexity 21 > 20); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_decimals_with_tax' is 53 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:5-6` -- add_decimals
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_decimals'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_decimals_with_tax'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:64-65` -- unused_decimal_helper
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'unused_decimal_helper'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'add_decimals_with_tax' has 12 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: high_complexity
- **impact/effort**: 3/3 (ratio 1.00)
- **why**: 'add_ints_with_overflow_check' has cyclomatic complexity 27 (threshold 10) [radon]
- **scorer notes**: impact 3 (complexity 27 > 20); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_ints_with_overflow_check' is 52 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:7-8` -- add_ints
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_ints'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_ints_with_overflow_check'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:65-66` -- dead_int_formatter
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'dead_int_formatter'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'add_ints_with_overflow_check' has 9 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'process_transaction' is 52 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'process_transaction' has 8 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:5-6` -- add_decimals
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_decimals' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:64-65` -- unused_decimal_helper
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'unused_decimal_helper' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:7-8` -- add_ints
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_ints' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\int_add.py:65-66` -- dead_int_formatter
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'dead_int_formatter' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'process_transaction' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\mixed_ops.py:62-63` -- unused_summary
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'unused_summary' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

## 🧹 Backlog (low ratio -- nice to have)

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: high_complexity
- **impact/effort**: 2/3 (ratio 0.67)
- **why**: 'process_transaction' has cyclomatic complexity 12 (threshold 10) [radon]
- **scorer notes**: impact 2 (baseline, no signals fired); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\decimal_add.py:64-65` -- unused_decimal_helper
- **type**: missing_docstring
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: Public function 'unused_decimal_helper' has no docstring
- **scorer notes**: Missing docstring for function 'unused_decimal_helper' has a minimal impact since the function is unused, and adding a docstring is a relatively low effort.

### `src\mixed_ops.py:8-59` -- process_transaction
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'process_transaction'
- **scorer notes**: impact 1 (missing_tests with 0 fan-in, likely a false positive); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src\mixed_ops.py:62-63` -- unused_summary
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'unused_summary'
- **scorer notes**: impact 1 (missing_tests with 0 fan-in, likely a false positive); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

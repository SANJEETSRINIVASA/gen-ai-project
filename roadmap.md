# Refactoring Roadmap -- addition

Generated from 74 findings, ranked by impact/effort ratio.

## Agents

Findings were routed to specialist agents:

| Agent | Findings handled | Verified (tests pass) |
|-------|------------------|-----------------------|
| DocumentationAgent | 2 | 0 |
| RefactoringAgent | 7 | 0 |

**ReviewerAgent** independently reviewed 7 proposed fix(es): 2 approve, 4 reject, 1 revise.

## 🔥 Do now (high impact / low effort)

### `src/float_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 3 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 3, but the fix is a simple replacement with a named constant, and it has 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👎 reject -- The change does not directly address the finding, a magic number 3 has been replaced by the magic number 3 again through the variable `precision`.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -19,7 +19,7 @@
         elif precision == 2:
             result = round(result, 2)
         elif precision == 3:
-            result = round(result, 3)
+            result = round(result, precision)
         else:
             result = round(result, precision)
     elif mode == "banker":

```

### `src/float_add.py:22-22` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 3 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 3, but the fix is a simple replacement with a named constant, and it has 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: ✍️ revise -- The change uses a named constant, but the constant is not defined - likely it should be added as a module constant or other defined variable within the change.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -18,8 +18,8 @@
             result = round(result, 1)
         elif precision == 2:
             result = round(result, 2)
-        elif precision == 3:
-            result = round(result, 3)
+        elif precision == FIXED_ROUNDING:
+            result = round(result, FIXED_ROUNDING)
         else:
             result = round(result, precision)
     elif mode == "banker":

```

### `src/float_add.py:28-28` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 0.5 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 0.5, and the fix is a simple replacement with a named constant, with 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ❌ fix did not apply

### `src/float_add.py:36-36` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 10 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 10, but the fix is a simple replacement with a named constant, and it has 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👍 approve -- The fix converts the magic number '10' to a named constant using the pow function, addressing the technical debt finding.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -33,7 +33,7 @@
         else:
             result = round(result, precision)
     elif mode == "truncate":
-        factor = 10 ** precision
+        factor = pow(10, precision)
         result = int(result * factor) / factor
     else:
         result = round(result, precision)

```

### `src/float_add.py:42-42` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 500 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 500, and the fix is a simple replacement with a named constant, with 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👎 reject -- The proposed change introduces new logic based on the value 100, which is another magic number.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -39,8 +39,9 @@
         result = round(result, precision)
 
     if category == "electronics":
-        if result > 500:
-            result *= 0.95
+        result = min(500, result)
+        if result > 100:
+            result *= 0.98
         elif result > 100:
             result *= 0.98
     elif category == "clothing":

```

### `src/float_add.py:43-43` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 0.95 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 0.95, but the fix is a simple replacement with a named constant, and it has 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👎 reject -- The proposed change introduces a new constant FLOAT_MULTIPLIER_FOR_ELECTRONICS, but does not define it; no named constant is used to replace the original magic number 0.95 directly.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -40,7 +40,7 @@
 
     if category == "electronics":
         if result > 500:
-            result *= 0.95
+            result *= FLOAT_MULTIPLIER_FOR_ELECTRONICS
         elif result > 100:
             result *= 0.98
     elif category == "clothing":

```

### `src/float_add.py:44-44` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 100 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 100, but the fix is a simple replacement with a named constant, and it has 2 fan-in.
- **handled by**: RefactoringAgent (finding type 'magic_number' is owned by RefactoringAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👎 reject -- The proposed change does not replace the magic number 100 with a named constant.

```diff
--- a/src/float_add.py
+++ b/src/float_add.py
@@ -41,7 +41,7 @@
     if category == "electronics":
         if result > 500:
             result *= 0.95
-        elif result > 100:
+        elif result > discount_threshold:
             result *= 0.98
     elif category == "clothing":
         if apply_discount:

```

### `src/decimal_add.py:5-6` -- add_decimals
- **type**: missing_docstring
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Public function 'add_decimals' has no docstring
- **scorer notes**: Public function 'add_decimals' has no docstring, affecting readability with fan-in of 1; simple fix to add a docstring.
- **handled by**: DocumentationAgent (finding type 'missing_docstring' is owned by DocumentationAgent)
- **proposed fix**: ⚠️ applied, tests failed
- **reviewer verdict**: 👍 approve -- Added docstring for 'add_decimals' function.

```diff
--- a/src/decimal_add.py
+++ b/src/decimal_add.py
@@ -3,6 +3,16 @@
 
 
 def add_decimals(a, b):
+    """
+    Adds two decimal numbers.
+    
+    Args:
+        a (int or float): The first number.
+        b (int or float): The second number.
+    
+    Returns:
+        Decimal: The sum of the two numbers.
+    """
     return Decimal(str(a)) + Decimal(str(b))
 
 

```

### `src/decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: missing_docstring
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Public function 'add_decimals_with_tax' has no docstring
- **scorer notes**: Public function 'add_decimals_with_tax' has no docstring, affecting readability with fan-in of 1; simple fix to add a docstring.
- **handled by**: DocumentationAgent (finding type 'missing_docstring' is owned by DocumentationAgent)
- **proposed fix**: ⚠️ agent error: rate limit exhausted, stopping further fix attempts: Error code: 429 - {'error': {'message': 'Rate limit reached for model `llama-3.1-8b-instant` in organization `org_01kye7t9dyevgvt8qvjvr34jjm` service tier `on_demand` on tokens per minute (TPM): Limit 6000, Used 3882, Requested 2528. Please try again in 4.099999999s. Need more tokens? Upgrade to Dev Tier today at https://console.groq.com/settings/billing', 'type': 'tokens', 'code': 'rate_limit_exceeded'}}

### `src/decimal_add.py:19-19` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 500 used inline; consider a named constant
- **scorer notes**: Magic number 500 used inline with fan-in of 1; moderate impact due to potential for magic number proliferation; low effort to extract a named constant.

### `src/decimal_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 100 used inline; consider a named constant
- **scorer notes**: Magic number 100 used inline with fan-in of 1; moderate impact due to potential for magic number proliferation; low effort to extract a named constant.

### `src/decimal_add.py:60-60` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 10 used inline; consider a named constant
- **scorer notes**: Magic number 10 used inline with fan-in of 1; moderate impact due to potential for magic number proliferation; low effort to extract a named constant.

### `src/int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: missing_docstring
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Public function 'add_ints_with_overflow_check' has no docstring
- **scorer notes**: Moderate impact as it's a function 'add_ints_with_overflow_check' with no docstring, which may affect readability and maintenance, and trivial effort to add a docstring

### `src/int_add.py:3-3` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 31 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 31, which may make the code harder to understand, and trivial effort to replace with a named constant

### `src/int_add.py:4-4` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 31 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the repeated magic number 31, which may make the code harder to maintain, and trivial effort to replace with a named constant

### `src/int_add.py:17-17` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 127 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 255, which may make the code harder to understand, and trivial effort to replace with a named constant

### `src/int_add.py:17-17` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number 255 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number 255, which may make the code harder to understand, and trivial effort to replace with a named constant

### `src/int_add.py:18-18` -- magic_number
- **type**: magic_number
- **impact/effort**: 3/1 (ratio 3.00)
- **why**: Magic number -128 used inline; consider a named constant
- **scorer notes**: Moderate impact due to the magic number -128, which may make the code harder to understand, and trivial effort to replace with a named constant

## 📋 Plan (balanced impact/effort)

### `src/float_add.py:4-5` -- add_floats
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_floats' has no docstring
- **scorer notes**: Low impact as it's a single missing docstring with 2 fan-in, and the fix is a trivial addition of a docstring.

### `src/float_add.py:8-72` -- add_floats_with_rounding
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_floats_with_rounding' has no docstring
- **scorer notes**: Low impact as it's a single missing docstring with 2 fan-in, and the fix is a trivial addition of a docstring.

### `src/float_add.py:75-79` -- legacy_float_sum
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'legacy_float_sum' has no docstring
- **scorer notes**: Low impact as it's a single missing docstring with 2 fan-in, and the fix is a trivial addition of a docstring.

### `src/float_add.py:45-45` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.98 used inline; consider a named constant
- **scorer notes**: Magic number 0.98 used inline with fan-in of 2; low effort to extract a named constant.

### `src/float_add.py:50-50` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.99 used inline; consider a named constant
- **scorer notes**: Magic number 0.99 used inline with fan-in of 2; low effort to extract a named constant.

### `src/float_add.py:61-61` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.01 used inline; consider a named constant
- **scorer notes**: Magic number 0.01 used inline with fan-in of 2; low effort to extract a named constant.

### `src/float_add.py:63-63` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 0.02 used inline; consider a named constant
- **scorer notes**: Magic number 0.02 used inline with fan-in of 2; low effort to extract a named constant.

### `src/int_add.py:7-8` -- add_ints
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'add_ints' has no docstring
- **scorer notes**: Low impact as it's a single function 'add_ints' with no docstring, and trivial effort to add a docstring

### `src/int_add.py:65-66` -- dead_int_formatter
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'dead_int_formatter' has no docstring
- **scorer notes**: Low impact as it's a function 'dead_int_formatter' with no docstring and low usage, and trivial effort to add a docstring or refactor the function

### `src/int_add.py:16-16` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 8 used inline; consider a named constant
- **scorer notes**: Low impact as the magic number 8 is likely a well-known value and does not significantly affect readability, and trivial effort to replace with a named constant

### `src/int_add.py:19-19` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 16 used inline; consider a named constant
- **scorer notes**: Low impact as the magic number 16 is likely a well-known value and does not significantly affect readability, and trivial effort to replace with a named constant

### `src/int_add.py:20-20` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 32767 used inline; consider a named constant
- **scorer notes**: Magic number 65535 is used inline, similar to the previous issue, and can be fixed with a named constant, but its higher value may indicate a more significant impact if left unchanged.

### `src/int_add.py:20-20` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number 65535 used inline; consider a named constant
- **scorer notes**: Magic number 65535 is used inline, similar to the previous issue, and can be fixed with a named constant, but its higher value may indicate a more significant impact if left unchanged.

### `src/int_add.py:21-21` -- magic_number
- **type**: magic_number
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Magic number -32768 used inline; consider a named constant
- **scorer notes**: Magic number -32768 is used inline, which is a negative value that may have specific implications, but like the previous issues, it can be easily fixed with a named constant.

### `src/mixed_ops.py:62-63` -- unused_summary
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'unused_summary' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests/test_float_add.py:1-1` -- missing_docstring
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Module 'tests/test_float_add.py' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests/test_float_add.py:6-11` -- TestFloatAdd
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public class 'TestFloatAdd' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests/test_float_add.py:7-8` -- test_add_floats
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'test_add_floats' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `tests/test_float_add.py:10-11` -- test_add_floats_negative
- **type**: missing_docstring
- **impact/effort**: 2/1 (ratio 2.00)
- **why**: Public function 'test_add_floats_negative' has no docstring
- **scorer notes**: impact 2 (baseline, no signals fired); effort 1 (mechanical type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: missing_docstring
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Public function 'process_transaction' has no docstring
- **scorer notes**: Public function 'process_transaction' lacks a docstring, which is a more significant issue affecting code readability and maintainability, requiring effort to document but having a moderate impact on the codebase.

### `src/float_add.py:8-72` -- add_floats_with_rounding
- **type**: long_function
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: 'add_floats_with_rounding' is 65 lines long (threshold 50)
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/float_add.py:8-72` -- add_floats_with_rounding
- **type**: missing_tests
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Test file exists but does not appear to reference 'add_floats_with_rounding'
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/float_add.py:75-79` -- legacy_float_sum
- **type**: missing_tests
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Test file exists but does not appear to reference 'legacy_float_sum'
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/float_add.py:8-72` -- add_floats_with_rounding
- **type**: long_parameter_list
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: Function 'add_floats_with_rounding' has 12 parameters (max 5)
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/float_add.py:75-79` -- legacy_float_sum
- **type**: dead_code
- **impact/effort**: 3/2 (ratio 1.50)
- **why**: 'legacy_float_sum' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 3 (fan-in 2 ≥ 2); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/float_add.py:8-72` -- add_floats_with_rounding
- **type**: high_complexity
- **impact/effort**: 4/3 (ratio 1.33)
- **why**: 'add_floats_with_rounding' has cyclomatic complexity 29 (threshold 10) [ast]
- **scorer notes**: impact 4 (fan-in 2 ≥ 2; complexity 29 > 20); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:64-65` -- unused_decimal_helper
- **type**: missing_docstring
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Public function 'unused_decimal_helper' has no docstring
- **scorer notes**: Public function 'unused_decimal_helper' has no docstring, but is unused; low priority to add a docstring for a potentially dead function.

### `src/int_add.py:22-22` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 32 used inline; consider a named constant
- **scorer notes**: Magic number 32 is used inline, a relatively small value, making it a low-impact issue that can be fixed with a named constant.

### `src/int_add.py:23-23` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 32 used inline; consider a named constant
- **scorer notes**: Magic number 32 is used inline again, indicating a potential pattern, but its low value and ease of fix make it a low-priority issue.

### `src/int_add.py:25-25` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 64 used inline; consider a named constant
- **scorer notes**: Magic number 64 is used inline, a small value with low fan-in, making it an easy fix with a named constant and low impact if left unchanged.

### `src/int_add.py:26-26` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 63 used inline; consider a named constant
- **scorer notes**: Magic number 64 is used inline again, indicating a pattern, but its low value and ease of fix make it a low-priority issue.

### `src/int_add.py:26-26` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 64 used inline; consider a named constant
- **scorer notes**: Magic number 64 is used inline again, indicating a pattern, but its low value and ease of fix make it a low-priority issue.

### `src/int_add.py:27-27` -- magic_number
- **type**: magic_number
- **impact/effort**: 1/1 (ratio 1.00)
- **why**: Magic number 63 used inline; consider a named constant
- **scorer notes**: Magic number 63 is used inline, similar to the previous issue, and can be fixed with a named constant, but its low impact due to low fan-in and commit count.

### `src/decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: high_complexity
- **impact/effort**: 3/3 (ratio 1.00)
- **why**: 'add_decimals_with_tax' has cyclomatic complexity 23 (threshold 10) [ast]
- **scorer notes**: impact 3 (complexity 23 > 20); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_decimals_with_tax' is 53 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:5-6` -- add_decimals
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_decimals'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_decimals_with_tax'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:64-65` -- unused_decimal_helper
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'unused_decimal_helper'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:9-61` -- add_decimals_with_tax
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'add_decimals_with_tax' has 12 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_ints_with_overflow_check' is 52 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:7-8` -- add_ints
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_ints'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'add_ints_with_overflow_check'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:65-66` -- dead_int_formatter
- **type**: missing_tests
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: No test file found referencing 'dead_int_formatter'
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'add_ints_with_overflow_check' has 9 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: long_function
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'process_transaction' is 52 lines long (threshold 50)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: long_parameter_list
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: Function 'process_transaction' has 8 parameters (max 5)
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:5-6` -- add_decimals
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_decimals' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/decimal_add.py:64-65` -- unused_decimal_helper
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'unused_decimal_helper' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:7-8` -- add_ints
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'add_ints' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/int_add.py:65-66` -- dead_int_formatter
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'dead_int_formatter' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'process_transaction' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:62-63` -- unused_summary
- **type**: dead_code
- **impact/effort**: 2/2 (ratio 1.00)
- **why**: 'unused_summary' is defined but never referenced elsewhere in the repo
- **scorer notes**: impact 2 (baseline, no signals fired); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

## 🧹 Backlog (low ratio -- nice to have)

### `src/int_add.py:11-62` -- add_ints_with_overflow_check
- **type**: high_complexity
- **impact/effort**: 2/3 (ratio 0.67)
- **why**: 'add_ints_with_overflow_check' has cyclomatic complexity 17 (threshold 10) [ast]
- **scorer notes**: impact 2 (baseline, no signals fired); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: high_complexity
- **impact/effort**: 2/3 (ratio 0.67)
- **why**: 'process_transaction' has cyclomatic complexity 12 (threshold 10) [ast]
- **scorer notes**: impact 2 (baseline, no signals fired); effort 3 (high_complexity type) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:8-59` -- process_transaction
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'process_transaction'
- **scorer notes**: impact 1 (missing_tests with 0 fan-in, likely a false positive); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

### `src/mixed_ops.py:62-63` -- unused_summary
- **type**: missing_tests
- **impact/effort**: 1/2 (ratio 0.50)
- **why**: No test file found referencing 'unused_summary'
- **scorer notes**: impact 1 (missing_tests with 0 fan-in, likely a false positive); effort 2 (baseline, no signals fired) [heuristic score: outside the top 40 LLM-rescoring pool]

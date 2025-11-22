# CEO Analytics Chatbot - Accuracy & Safety Contract

## 🎯 **Mission-Critical Guarantee**

**This system is CEO-facing. Accuracy and traceability are more important than always answering.**

Every numeric value in every response is **fully traceable** to database queries on canonical fact tables.

---

## 📋 **Numeric Safety Rules**

### **Rule 1: Database-First Numeric Logic**
**ALL numeric values (amounts, counts, percentages, variances) must come ONLY from database queries.**

✅ **Allowed**:
- `SELECT SUM(value) FROM fact_finance_kpi WHERE...`
- Calculations from verified DB values (e.g., `current - previous`)
- Percentage changes from verified values

❌ **Forbidden**:
- LLM inventing a number
- "Guessing" a likely value
- Adjusting a value based on context
- Placeholder values like `123.45` or `N`

### **Rule 2: No Numeric Hallucinations**
The LLM must NEVER:
- Invent a number
- Estimate or approximate
- Modify a verified number
- Fill in missing data with fabricated values

### **Rule 3: Explicit Missing Data Handling**
If data is missing, empty, or inconsistent:

**Response Template**:
```
"Data for this KPI and period is not available or incomplete in the warehouse."
```

**DO NOT**:
- Output fabricated numbers
- Use phrases like "approximately" or "estimated" for missing data
- Assume values based on trends

---

## 🔍 **Full Traceability System**

Every numeric answer includes complete trace information:

### **TraceContext Object**
```python
{
  "sql_traces": [
    {
      "query": "SELECT SUM(value) FROM fact_finance_kpi WHERE...",
      "tables": ["fact_finance_kpi"],
      "filters": {"year": 2024, "month": 11, "scenario": "Actual"},
      "parameters": {"entity": "Department A"},
      "row_count": 145,
      "execution_time_ms": 23.5,
      "timestamp": "2024-11-22T10:30:00Z"
    }
  ],
  "numeric_values": [
    {
      "value": 2500000.0,
      "label": "Revenue",
      "source_table": "fact_finance_kpi",
      "filters_applied": {"year": 2024, "month": 11},
      "aggregation": "SUM",
      "sql_trace_id": 0
    }
  ],
  "data_completeness": 1.0,
  "warnings": [],
  "errors": []
}
```

### **Response Schema**
Every response follows this structure:

```json
{
  "answer": "Revenue increased 23.4% to $2.5M in November 2024",
  "trace": {
    "sql_traces": [...],
    "numeric_values": [...],
    "data_completeness": 1.0,
    "warnings": [],
    "errors": []
  },
  "confidence": 1.0
}
```

---

## ✅ **Validation Layer**

### **Pre-LLM Validation**
Before calling LLM:
1. Extract all numeric values from DB
2. Package in `TraceContext`
3. Pass to LLM as structured JSON

### **Post-LLM Validation**
After LLM generates response:
1. Extract all numbers from LLM output
2. Verify each number exists in input `TraceContext`
3. **Reject response if ANY fabricated numbers detected**
4. Fall back to deterministic template

### **Validation Example**
```python
from app.core.validation import NumericValidator
from app.core.trace import TraceContext

# Create trace with verified numbers
trace = TraceContext()
trace.add_numeric_value(
    value=2500000.0,
    label="Revenue",
    source_table="fact_finance_kpi",
    filters_applied={"year": 2024, "month": 11},
    aggregation="SUM"
)

# LLM generates response
llm_response = "Revenue increased to $2.5M (23.4% growth)"

# Validate
is_valid, violations = NumericValidator.validate_response(
    llm_response,
    trace,
    strict=True
)

if not is_valid:
    # Use safe fallback
    response = NumericValidator.create_safe_fallback(trace)
```

---

## 🔒 **Prompt Safety Template**

**ALL LLM prompts use the standard safety wrapper**:

```python
from app.core.prompts import PromptSafety

prompt = PromptSafety.wrap_prompt(
    task_description="Generate CEO summary",
    input_data={
        "metric": "Revenue",
        "current_value": 2500000.0,
        "previous_value": 2100000.0,
        "percent_change": 19.05
    },
    output_format='{"title": "...", "description": "..."}'
)
```

This automatically adds:
- "Do NOT invent or modify numeric values"
- "Use ONLY values from INPUT DATA"
- "If number missing, explicitly say it is missing"

---

## 🧪 **Test Harness**

### **Accuracy Verification Test**
```bash
python -m pytest backend/tests/test_accuracy.py -v
```

**Test Flow**:
1. Seed database with known values:
   - Revenue: $1,000,000
   - Cost: $600,000
   - Entity: "TestEntity"
   - Period: 2024-11

2. Query system: "What is the 2024 YTD Revenue for TestEntity?"

3. Verify:
   - Response numeric value == $1,000,000 (exact match)
   - Trace contains correct SQL
   - Trace shows correct filters
   - No fabricated numbers

**Pass Criteria**:
- ✅ DB value matches response value exactly
- ✅ Trace shows correct SQL query
- ✅ No hallucinated numbers
- ✅ If data missing → explicit error message

---

## 📊 **Conservative Behavior**

When data is incomplete or ambiguous:

### **Scenario 1: Missing Month**
**Query**: "What was revenue in February 2024 for Department A?"
**DB**: No data for February 2024

**Response**:
```json
{
  "answer": "Data for Revenue in February 2024 for Department A is not available in the warehouse.",
  "trace": {
    "sql_traces": [{...}],
    "numeric_values": [],
    "data_completeness": 0.0,
    "errors": ["No data found for specified filters"]
  },
  "confidence": 0.0
}
```

### **Scenario 2: Partial Data**
**Query**: "What is Q4 2024 revenue?"
**DB**: Only Oct and Nov 2024 available (Dec missing)

**Response**:
```json
{
  "answer": "Partial data available for Q4 2024. October: $2.1M, November: $2.5M. December data is not yet available.",
  "trace": {
    "sql_traces": [{...}],
    "numeric_values": [
      {"value": 2100000, "label": "October Revenue", ...},
      {"value": 2500000, "label": "November Revenue", ...}
    ],
    "data_completeness": 0.67,
    "warnings": ["December 2024 data not available"]
  },
  "confidence": 0.67
}
```

---

## 🚀 **Production Checklist**

Before deploying to CEO:

- [ ] All numbers traced to DB queries
- [ ] Validation layer active
- [ ] Prompt safety templates used
- [ ] Test harness passing
- [ ] Data completeness warnings surfaced
- [ ] Missing data handled explicitly
- [ ] Trace context included in responses
- [ ] No fabricated numbers in any response

---

## 🔧 **Debugging Numeric Issues**

### **If a number seems wrong:**

1. **Check the trace**:
   ```python
   response["trace"]["numeric_values"]
   ```

2. **Verify SQL query**:
   ```python
   response["trace"]["sql_traces"][0]["query"]
   ```

3. **Run SQL directly**:
   ```sql
   -- Copy SQL from trace and run in DB
   ```

4. **Compare results**:
   - DB result == Response number? ✅
   - DB result != Response number? 🚨 **BUG - REJECT RESPONSE**

### **If LLM fabricates a number:**

1. **Validation catches it** → Falls back to safe template
2. **Log the violation** → Review prompt safety
3. **Update prompt** → Add more explicit instructions
4. **Re-test** → Verify fabrication prevented

---

## 📝 **Implementation Guidelines**

### **For Developers Adding Features:**

1. **Always create TraceContext**:
   ```python
   from app.core.trace import TraceContext
   trace = TraceContext()
   ```

2. **Add every SQL query to trace**:
   ```python
   trace_id = trace.add_sql_trace(
       query=sql_str,
       tables=["fact_finance_kpi"],
       filters={"year": 2024},
       parameters=params,
       row_count=len(results),
       execution_time_ms=exec_time
   )
   ```

3. **Add every numeric value to trace**:
   ```python
   trace.add_numeric_value(
       value=result_value,
       label="Revenue",
       source_table="fact_finance_kpi",
       filters_applied=filters,
       aggregation="SUM",
       sql_trace_id=trace_id
   )
   ```

4. **Use safe prompts**:
   ```python
   from app.core.prompts import PromptSafety
   prompt = PromptSafety.wrap_prompt(...)
   ```

5. **Validate LLM output**:
   ```python
   from app.core.validation import NumericValidator
   is_valid, violations = NumericValidator.validate_response(
       llm_output, trace, strict=True
   )
   ```

6. **Return complete response**:
   ```python
   return {
       "answer": final_answer,
       "trace": trace.to_dict(),
       "confidence": trace.data_completeness
   }
   ```

---

## 🎓 **Training Examples**

See `backend/tests/examples/` for complete examples:
- `test_revenue_query.py` - Simple revenue query
- `test_variance_calculation.py` - Budget vs Actual
- `test_missing_data.py` - Handling incomplete data
- `test_hallucination_prevention.py` - Validation layer

---

**Remember: This is CEO-facing. When in doubt, be explicit about data limitations rather than fabricating numbers.**

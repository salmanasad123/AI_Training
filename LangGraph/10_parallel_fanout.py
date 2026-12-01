"""
Day 2 Demo 4: Parallel Fan-Out with Send() for Concurrent Task Execution
==========================================================================

This file demonstrates how to spawn multiple parallel workers dynamically using
Send() - useful when N identical (or similar) tasks need to run concurrently.

Learning Objectives:
- Understand when parallel execution is better than sequential
- Use Send() to spawn dynamic parallel branches
- Learn why reducers are required for parallel workers
- Implement a practical example: Run multiple tests in parallel
- Understand the difference from Supervisor (Supervisor = sequential routing)

Key Concepts:
- Send(): Creates dynamic parallel branches (number determined at runtime)
- Reducers: Required on State fields that multiple workers will update
  → operator.add: Concatenate lists
  → Callable reducer: Custom merge logic
- Not truly parallel: LangGraph still executes in order, but with same timestamp
- Useful for: Batch processing, fan-out tasks (API test suite, UI tests, etc.)
- Different from Supervisor: Supervisor routes sequentially, Send() parallelizes
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 10: Parallel Fan-Out with Send()")
print("="*70)

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from langgraph.checkpoint.memory import MemorySaver

print("\n[Checking LangGraph imports]")
print("✓ Send imported for parallel execution")
print("✓ StateGraph imported")


# ============================================================================
# THE PROBLEM: Sequential Processing is Slow
# ============================================================================
print("\n" + "="*70)
print("The Problem: Sequential Processing Wastes Time")
print("="*70)

print("\n[Scenario: Running Test Suite]")
print("-" * 70)

test_suite = [
    ("API Tests", "2 seconds"),
    ("UI Tests", "5 seconds"),
    ("Database Tests", "3 seconds"),
    ("Security Tests", "4 seconds"),
    ("Performance Tests", "2 seconds")
]

print("\nTest suite (5 test groups):")
for name, duration in test_suite:
    print(f"  • {name}: {duration} to run")

print("\n[Scenario 1: Sequential (slow)]")
print("  Run each test after the previous one completes")
print("  • API Tests: 0-2 sec")
print("  • UI Tests: 2-7 sec")
print("  • Database: 7-10 sec")
print("  • Security: 10-14 sec")
print("  • Performance: 14-16 sec")
print("  → Total time: 16 seconds")

print("\n[Scenario 2: Parallel (fast) ✓")
print("  Run all tests at the same time")
print("  • All tests: 0-5 sec (longest one)")
print("  → Total time: 5 seconds")

print("\n[The Question]")
print("  How do we coordinate N parallel workers in LangGraph?")
print("  Answer: Use Send() to spawn parallel branches!")

# Wait for user to continue
input("\n👉 Press ENTER to learn about Send()...")
print()


# ============================================================================
# THE SOLUTION: Send() for Parallel Execution
# ============================================================================
print("\n" + "="*70)
print("The Solution: Send() for Parallel Branches")
print("="*70)

print("\n[Flow Diagram]")
print("""
START
  │
  ▼
prepare_tests_node
  │
  ├─→ Send(("run_test", {"test_name": "API Tests", ...}))
  ├─→ Send(("run_test", {"test_name": "UI Tests", ...}))
  ├─→ Send(("run_test", {"test_name": "Database Tests", ...}))
  ├─→ Send(("run_test", {"test_name": "Security Tests", ...}))
  └─→ Send(("run_test", {"test_name": "Performance Tests", ...}))
       │
       ▼
  run_test_node (invoked 5 times in parallel)
  │   │   │   │   │
  ▼   ▼   ▼   ▼   ▼
  Results aggregated by reducer
  │
  ▼
aggregate_results_node
  │
  ▼
END
""")

print("\n[Key Points About Send()]")
print("  • Returns list of (node_name, dict) tuples")
print("  • Each tuple schedules one invocation of a node")
print("  • Number of workers determined at runtime")
print("  • All workers receive a subset of work (via dict)")
print("  • All workers run 'in parallel' (concurrent state)")
print("  • Results MUST be aggregated by reducer")

print("\n[Critical: Reducers for Parallel Workers]")
print("  • When N workers update same State field → need reducer")
print("  • Reducer = how to merge N results into 1")
print("  • Example: Annotated[list[str], operator.add]")
print("    → 5 workers each return ['result1']")
print("    → Reducer concatenates: ['r1'] + ['r2'] + ['r3'] + ... = all results")
print("  • Without reducer → ERROR!")

# Wait for user to continue
input("\n👉 Press ENTER to see Send() syntax...")
print()


# ============================================================================
# Send() Syntax
# ============================================================================
print("\n" + "="*70)
print("Send() Syntax Deep Dive")
print("="*70)

print("\n[Basic Send() Example]")
print("""
def prepare_tests_node(state: TestState):
    test_cases = ["API", "UI", "Database"]
    
    # Create parallel task for each test
    return [
        Send("run_test", {"test_name": test, ...})
        for test in test_cases
    ]

Explanation:
  • Send(node_name, dict_to_pass)
  • node_name: Which node to invoke
  • dict_to_pass: Partial State for that invocation
  • Returns: List of Send objects
  • LangGraph schedules ALL of them 'in parallel'
""")

print("\n[State Merging After Send()]")
print("""
When all Send() workers complete:
  1. Each worker returns: Command(update={...}) or just dict
  2. Reducer merges results:
     - For Annotated[list, operator.add]:
       worker1 returns [item1]
       worker2 returns [item2]
       Result: [item1, item2] (concatenated)
  3. Next node sees full merged State
  
  Without reducer: ERROR - LangGraph doesn't know how to merge!
""")

print("\n[Example with Reducer]")
print("""
class ParallelTestState(TypedDict):
    # This field will be updated by multiple workers
    # Reducer tells LangGraph: concatenate the lists
    test_results: Annotated[list[dict], operator.add]

def run_test_node(state: ParallelTestState) -> dict:
    # Each worker returns a partial update
    return {
        "test_results": [{
            "test_name": state.get("test_name"),
            "status": "passed",
            "duration": 2.5
        }]
    }

Result:
  worker1 returns: [{"test_name": "API", ...}]
  worker2 returns: [{"test_name": "UI", ...}]
  Reducer adds: [{"test_name": "API", ...}, {"test_name": "UI", ...}]
  Next node gets full list!
""")

# Wait for user to continue
input("\n👉 Press ENTER to implement the parallel test workflow...")
print()


# ============================================================================
# Define State with Reducer
# ============================================================================
print("\n" + "="*70)
print("Step 1: Define State with Reducer")
print("="*70)

class ParallelTestState(TypedDict):
    """State for parallel test execution"""
    
    # Input - list of tests to run
    tests_to_run: list[str]
    
    # For current worker - which test is this?
    test_name: str
    
    # Output - accumulate results from all workers
    test_results: Annotated[list[dict], operator.add]
    
    # Summary after all complete
    summary: str


print("\nParallelTestState fields:")
print("  • tests_to_run: Input - which tests to run")
print("  • test_name: Per-worker field - which test is this worker handling?")
print("  • test_results: OUTPUT - accumulates results from ALL workers")
print("    → Annotated[list[dict], operator.add] = use reducer!")
print("    → Each worker appends its results (not replaces)")
print("  • summary: Final summary after all complete")

print("\n⚠️  Critical: test_results has REDUCER")
print("  Annotated[list[dict], operator.add]")
print("  This tells LangGraph: merge by concatenating lists")

# Wait for user to continue
input("\n👉 Press ENTER to implement the nodes...")
print()


# ============================================================================
# Nodes
# ============================================================================
print("\n" + "="*70)
print("Step 2: Implement Nodes")
print("="*70)

def prepare_tests_node(state: ParallelTestState) -> list[Send]:
    """
    Coordinator node: Create parallel Send() for each test
    
    Key pattern:
    - Read tests_to_run from input
    - For each test, return Send() to invoke run_test_node
    - Each Send() gets its own test_name in the dict
    - LangGraph schedules all Send()s to run 'in parallel'
    """
    
    print(f"\n[prepare_tests_node]")
    print(f"  Input: {len(state['tests_to_run'])} tests to run")
    print(f"  Tests: {state['tests_to_run']}")
    
    # Create one Send() for each test
    sends = []
    for test_name in state["tests_to_run"]:
        print(f"    → Preparing test: {test_name}")
        
        send = Send(
            "run_test",  # Node to invoke
            {
                "test_name": test_name,
                "tests_to_run": [],  # Empty for workers
                "test_results": [],  # Will accumulate
                "summary": ""
            }
        )
        sends.append(send)
    
    print(f"\n  Scheduled {len(sends)} parallel test executions")
    print(f"  Each test will run 'in parallel' (concurrent state)")
    
    return sends


def run_test_node(state: ParallelTestState) -> dict:
    """
    Worker node: Execute one test
    
    Key pattern:
    - Each invocation handles ONE test (passed via test_name)
    - Simulate running the test
    - Return partial State with results
    - Reducer will merge all workers' results into test_results list
    """
    
    test_name = state.get("test_name", "Unknown")
    
    print(f"\n[run_test_node] Running: {test_name}")
    
    # Simulate test execution
    import time
    import random
    
    # In real scenario, run actual test
    duration = random.uniform(1.0, 3.0)
    status = random.choice(["passed", "passed", "passed", "failed"])
    
    print(f"  Duration: {duration:.2f}s")
    print(f"  Status: {status}")
    
    # Return partial State
    # The "test_results" will be merged by the reducer
    return {
        "test_results": [{
            "test_name": test_name,
            "status": status,
            "duration": f"{duration:.2f}s"
        }]
    }


def aggregate_results_node(state: ParallelTestState) -> dict:
    """
    Aggregator node: Summarize results from all parallel workers
    
    Key pattern:
    - By now, test_results contains ALL worker results (merged by reducer)
    - Analyze aggregate results
    - Create summary
    """
    
    print(f"\n[aggregate_results_node]")
    
    results = state.get("test_results", [])
    print(f"  Received {len(results)} test results from parallel workers")
    
    # Analyze results
    passed = sum(1 for r in results if r.get("status") == "passed")
    failed = sum(1 for r in results if r.get("status") == "failed")
    
    print(f"\n  Summary:")
    print(f"    Passed: {passed}")
    print(f"    Failed: {failed}")
    
    for result in results:
        status_icon = "✓" if result["status"] == "passed" else "✗"
        print(f"    {status_icon} {result['test_name']}: {result['status']} " +
              f"({result['duration']})")
    
    summary = f"Test run complete: {passed} passed, {failed} failed"
    
    return {"summary": summary}


print("✓ Nodes implemented:")
print("  • prepare_tests_node: Creates Send() for each test")
print("  • run_test_node: Executes one test (invoked in parallel)")
print("  • aggregate_results_node: Summarizes all results")

# Wait for user to continue
input("\n👉 Press ENTER to build the graph...")
print()


# ============================================================================
# Build Graph
# ============================================================================
print("\n" + "="*70)
print("Step 3: Build Graph with Send()")
print("="*70)

builder = StateGraph(ParallelTestState)

print("\n[Adding nodes]")

builder.add_node("prepare_tests", prepare_tests_node)
print("  ✓ prepare_tests (coordinator)")

builder.add_node("run_test", run_test_node)
print("  ✓ run_test (worker - invoked multiple times in parallel)")

builder.add_node("aggregate_results", aggregate_results_node)
print("  ✓ aggregate_results (summarizer)")

print("\n[Setting up edges]")

builder.add_edge(START, "prepare_tests")
print("  ✓ START → prepare_tests")

# From prepare_tests, Send() will route to run_test
# (not an explicit edge - prepare_tests returns Send() objects)

builder.add_edge("run_test", "aggregate_results")
print("  ✓ run_test → aggregate_results (after all workers complete)")

builder.add_edge("aggregate_results", END)
print("  ✓ aggregate_results → END")

print("\n[Compiling graph]")

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

print("  ✓ Graph compiled with MemorySaver")

# Wait for user to continue
input("\n👉 Press ENTER to run the parallel workflow...")
print()


# ============================================================================
# Run Workflow
# ============================================================================
print("\n" + "="*70)
print("Step 4: Run the Parallel Workflow")
print("="*70)

print("\n[Setup]")

thread_id = "parallel-tests-1"
config = {"configurable": {"thread_id": thread_id}}

initial_state = {
    "tests_to_run": [
        "API Tests",
        "UI Tests",
        "Database Tests",
        "Security Tests",
        "Performance Tests"
    ],
    "test_name": "",
    "test_results": [],
    "summary": ""
}

print(f"  thread_id: '{thread_id}'")
print(f"  tests_to_run: {len(initial_state['tests_to_run'])} tests")

print("\n[Running workflow - Send() will spawn parallel workers]")
print("-" * 70)

result = graph.invoke(initial_state, config=config)

print("-" * 70)

print("\n[Workflow Completed]")
print(f"\nResults Summary:")
print(f"  Total tests: {len(result.get('test_results', []))}")
print(f"\n  Individual results:")
for res in result.get('test_results', []):
    status_icon = "✓" if res.get('status') == 'passed' else "✗"
    print(f"    {status_icon} {res['test_name']}: {res['status']}")

print(f"\n  Summary: {result.get('summary', 'N/A')}")

# Wait for user to continue
input("\n👉 Press ENTER to analyze what happened...")
print()


# ============================================================================
# How Send() Works
# ============================================================================
print("\n" + "="*70)
print("How Send() Works: Execution Trace")
print("="*70)

print("\n[Execution Order]")
print("""
1. START
   ↓
2. prepare_tests_node()
   • Reads: tests_to_run = ["API", "UI", "Database", "Security", "Perf"]
   • For each test, creates: Send("run_test", {"test_name": "API", ...})
   • Returns list of 5 Send() objects
   • Action: Schedule all 5 invocations of run_test_node
   
   ↓
   
3. run_test_node() [INVOKED 5 TIMES CONCURRENTLY]
   
   Invocation 1: test_name="API"       Invocation 2: test_name="UI"
   • Run API tests                      • Run UI tests
   • Return: test_results=[{api_res}]   • Return: test_results=[{ui_res}]
   
   Invocation 3: test_name="Database"  Invocation 4: test_name="Security"
   • Run Database tests                 • Run Security tests
   • Return: test_results=[{db_res}]    • Return: test_results=[{sec_res}]
   
   Invocation 5: test_name="Perf"
   • Run Performance tests
   • Return: test_results=[{perf_res}]
   
   ↓
   
4. REDUCER MERGES RESULTS
   
   Input from all 5 workers:
     worker1: [{"test_name": "API", ...}]
     worker2: [{"test_name": "UI", ...}]
     worker3: [{"test_name": "Database", ...}]
     worker4: [{"test_name": "Security", ...}]
     worker5: [{"test_name": "Perf", ...}]
   
   Reducer (operator.add): Concatenate lists
     [api_res] + [ui_res] + [db_res] + [sec_res] + [perf_res]
     = [api_res, ui_res, db_res, sec_res, perf_res]
   
   Result: State now has ALL results in test_results list
   
   ↓
   
5. aggregate_results_node()
   • Reads: test_results = [all 5 results]
   • Analyze: count passed, failed
   • Create summary
   • Return: {"summary": "..."}
   
   ↓
   
6. END
""")

print("\n[Key Insight: Reducer is ESSENTIAL]")
print("""
WITHOUT Reducer:
  worker1 updates test_results = [{"test": "API", ...}]
  worker2 updates test_results = [{"test": "UI", ...}]
  LangGraph: "How do I merge these???" → ERROR!

WITH Reducer (operator.add):
  worker1 returns [{"test": "API", ...}]
  worker2 returns [{"test": "UI", ...}]
  Reducer: [api] + [ui] = [api, ui] ✓
  LangGraph: "Merge by concatenating" ✓
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Send() vs Supervisor comparison...")
print()


# ============================================================================
# Send() vs Supervisor
# ============================================================================
print("\n" + "="*70)
print("Send() vs Supervisor: When to Use Which")
print("="*70)

print("""
╔════════════════════════════════════════════════════════════════════╗
║ Characteristic   │ Send()           │ Supervisor              ║
╠════════════════════════════════════════════════════════════════════╣
║ Execution        │ Parallel         │ Sequential              ║
║                  │ (concurrent)     │ (one after one)         ║
║──────────────────│──────────────────│─────────────────────────║
║ Number of Tasks  │ Determined at    │ Fixed (each role)       ║
║                  │ runtime (N)      │                         ║
║──────────────────│──────────────────│─────────────────────────║
║ Task Type        │ All identical    │ Each role has           ║
║                  │ (or similar)     │ different logic         ║
║──────────────────│──────────────────│─────────────────────────║
║ Routing          │ All to same node │ Conditional routing     ║
║                  │                  │ (supervisor decides)    ║
║──────────────────│──────────────────│─────────────────────────║
║ Result Merge     │ Reducer required │ Command(update=...)     ║
║                  │ Annotated[list,  │                         ║
║                  │ operator.add]    │                         ║
║──────────────────│──────────────────│─────────────────────────║
║ Use Case         │ Fan-out tasks:   │ Multi-role workflow:    ║
║                  │ • Run N tests    │ • Designer → Eng →      ║
║                  │   in parallel    │   Reviewer              ║
║                  │ • Process N      │ • Classifier →          ║
║                  │   items          │   Handler               ║
║                  │ • Scrape N URLs  │ • Router → Worker       ║
║                  │   concurrently   │                         ║
║──────────────────│──────────────────│─────────────────────────║
║ Example          │ Run 10 tests at  │ Test Designer →         ║
║                  │ once (5s each)   │ Automation Eng →        ║
║                  │ vs sequential    │ QA Reviewer             ║
║                  │ (50s)            │ (sequential roles)      ║
╚════════════════════════════════════════════════════════════════════╝

RULE OF THUMB:
  • Send() = "Run N tasks in parallel"
  • Supervisor = "Route through N different roles"
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Real-World Examples...")
print()


# ============================================================================
# Real-World Examples
# ============================================================================
print("\n" + "="*70)
print("Real-World Use Cases for Send()")
print("="*70)

examples = {
    "1. Test Automation": {
        "Task": "Run test suite with 50 tests",
        "Sequential": "50 tests × 2s each = 100s total",
        "With Send()": "50 tests in parallel = 2s total",
        "Setup": "prepare_tests() returns Send() for each test"
    },
    "2. API Integration": {
        "Task": "Call 20 vendor APIs for price comparison",
        "Sequential": "20 calls × 0.5s each = 10s total",
        "With Send()": "20 calls in parallel = 0.5s total",
        "Setup": "prepare_requests() returns Send() for each API"
    },
    "3. Data Processing": {
        "Task": "Process 1000 CSV files",
        "Sequential": "1000 × 100ms = 100s total",
        "With Send()": "Process 10 at a time, 100 batches = 10s total",
        "Setup": "prepare_batches() returns Send() for each batch"
    },
    "4. Web Scraping": {
        "Task": "Scrape 100 product pages",
        "Sequential": "100 × 1s = 100s total",
        "With Send()": "100 pages parallel = 1s total",
        "Setup": "prepare_scrapes() returns Send() for each URL"
    },
    "5. Content Moderation": {
        "Task": "Check 1000 user comments for violations",
        "Sequential": "1000 × 100ms = 100s total",
        "With Send()": "1000 in parallel = 100ms total",
        "Setup": "prepare_checks() returns Send() for each comment"
    }
}

for example, details in examples.items():
    print(f"\n{example}")
    for key, value in details.items():
        print(f"  {key}: {value}")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Send() for Parallel Execution")
print("="*70)

print("\n✓ Send() Creates Dynamic Parallel Branches")
print("  • Returns list of (node_name, dict) tuples")
print("  • Each tuple schedules one invocation")
print("  • Number determined at runtime (N can be any size)")
print("  • All workers run 'in parallel'")

print("\n✓ Reducer is REQUIRED for Parallel Workers")
print("  • Multiple workers update same State field")
print("  • Annotated[list[str], operator.add] = concatenate")
print("  • Custom reducer for complex merge logic")
print("  • Without reducer → ERROR!")

print("\n✓ Implementation Pattern")
print("  1. Define State with reducer on output field")
print("  2. Create coordinator node: returns list[Send()]")
print("  3. Create worker node: handles one task")
print("  4. Worker returns dict with partial State update")
print("  5. Reducer merges all worker results")

print("\n✓ Timing Benefits")
print("  • 10 sequential tasks @ 1s each = 10s total")
print("  • 10 parallel tasks @ 1s each = 1s total")
print("  • 10x speedup for I/O-bound work")

print("\n✓ NOT True Parallelism")
print("  • LangGraph still executes state transitions sequentially")
print("  • But logically concurrent (all timestamp = same)")
print("  • For true parallelism use asyncio/threading")

print("\n✓ When to Use Send()")
print("  ✓ N identical tasks (all tests, all API calls, etc.)")
print("  ✓ Number determined at runtime (not hardcoded)")
print("  ✓ Results need to be accumulated/merged")
print("  ✓ Performance benefit from parallelism matters")
print("  ✗ Tasks are different roles (use Supervisor instead)")
print("  ✗ Sequential dependencies required (use linear chain)")

print("\n" + "="*70)
print("\n✓ Ready for Demo 11: Production Patterns!")
print("  (See: 11_production_patterns.py)")
print("\n" + "="*70)

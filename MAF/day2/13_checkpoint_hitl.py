"""
Day 2 - Demo 13: CHECKPOINTING & HUMAN-IN-THE-LOOP (HITL)
==========================================================

Slide 15 concept
----------------
High-risk actions (refunds, deployments, external emails) need human sign-off.
MAF workflows support this natively:

  * ctx.request_info(request, ResponseType)
        -> an executor asks the OUTSIDE WORLD for input. The workflow emits a
           `request_info` event and goes IDLE (no thread spinning, no compute).
  * @response_handler
        -> the method that receives the human's answer when it arrives.
  * CheckpointStorage (InMemoryCheckpointStorage / FileCheckpointStorage / ...)
        -> the workflow's complete state is saved at every SUPERSTEP boundary.
           You can resume after a crash, a deploy, or a 3-day wait for a manager.
  * workflow.run(checkpoint_id=..., responses={request_id: answer})
        -> restore from a checkpoint AND deliver the human's answer in one call.

Analogy: an expense report waiting in your manager's inbox. The system saves it
and resumes the moment they click "Approve" the next morning.

The workflow in this demo
-------------------------
    RefundDrafter (AI: structured output)
         │ amount <= $100                 │ amount > $100
         ▼                                ▼
    AutoRefund (no human)           ApprovalGate --request_info--> 🧑 YOU decide
                                         │ approved          │ rejected
                                         ▼                   ▼
                                    ExecuteRefund        (output: rejected)

What this demo shows
--------------------
  STEP 1  Small refund -> auto-approved path, no human needed.
  STEP 2  Large refund -> workflow PAUSES and asks for approval. Checkpoints hit disk.
  STEP 3  💥 Simulated server restart - all in-memory objects are destroyed.
  STEP 4  YOU approve/reject at the keyboard -> a NEW workflow instance resumes from disk.
  STEP 5  Checkpoint history (time-travel debugging).

Run:
    python day2/13_checkpoint_hitl.py
"""

import asyncio
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Never

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel, Field  # noqa: E402

from agent_framework import (  # noqa: E402
    Agent,
    Case,
    Default,
    Executor,
    FileCheckpointStorage,
    WorkflowBuilder,
    WorkflowContext,
    handler,
    register_checkpoint_type,
    response_handler,
)

from common.demo_utils import (  # noqa: E402
    agent_says,
    ask,
    banner,
    bold,
    code,
    cyan,
    dim,
    explain,
    get_chat_client,
    green,
    info,
    pause,
    red,
    step,
    takeaways,
    user_says,
    yellow,
)

CHECKPOINT_DIR = Path(__file__).resolve().parents[1] / ".checkpoints"
AUTO_APPROVE_LIMIT = 100.0
WORKFLOW_NAME = "refund_approval"  # stable name -> lets a NEW process find old checkpoints


# =============================================================================
# Typed messages
# =============================================================================
class RefundDraft(BaseModel):
    order_id: str = Field(description="Order ID like ORD-104")
    amount: float = Field(description="Refund amount in USD")
    reason: str = Field(description="Short reason for the refund")


@dataclass
class ApprovalRequest:
    """What we show the human reviewer."""
    question: str
    draft: RefundDraft


@dataclass
class HumanDecision:
    """What the human sends back."""
    approved: bool
    reviewer: str
    note: str = ""


# FileCheckpointStorage only un-pickles ALLOW-LISTED types (security!).
# Our own message types must be registered, otherwise checkpoints can't be saved/restored.
for _cls in (RefundDraft, ApprovalRequest, HumanDecision):
    register_checkpoint_type(_cls)


# =============================================================================
# Executors
# =============================================================================
class RefundDrafter(Executor):
    """AI step: turn a free-text request into a structured RefundDraft."""

    def __init__(self):
        super().__init__(id="drafter")
        self.agent = Agent(
            client=get_chat_client(),
            name="RefundDrafter",
            instructions="Extract a refund draft (order id, amount in USD, reason) from the request.",
        )

    @handler
    async def draft(self, request: str, ctx: WorkflowContext[RefundDraft]) -> None:
        result = await self.agent.run(request, options={"response_format": RefundDraft, "think": False})
        draft: RefundDraft = result.value
        print(yellow(f"     📝 [drafter] {draft.order_id} ${draft.amount:.2f} - {draft.reason}"))
        await ctx.send_message(draft)


class AutoRefund(Executor):
    @handler
    async def run_auto(self, draft: RefundDraft, ctx: WorkflowContext[Never, str]) -> None:
        print(green(f"     ✅ [auto] ${draft.amount:.2f} <= ${AUTO_APPROVE_LIMIT:.0f} - no human needed"))
        await ctx.yield_output(f"Refund of ${draft.amount:.2f} for {draft.order_id} AUTO-APPROVED and issued.")


class ApprovalGate(Executor):
    """Pauses the workflow and asks a human."""

    def __init__(self):
        super().__init__(id="approval_gate")

    @handler
    async def request_approval(self, draft: RefundDraft, ctx: WorkflowContext[RefundDraft]) -> None:
        print(red(f"     ✋ [gate] ${draft.amount:.2f} > ${AUTO_APPROVE_LIMIT:.0f} - requesting human approval"))
        # Ask the outside world. Expect a HumanDecision back. The workflow goes idle here.
        await ctx.request_info(
            ApprovalRequest(question=f"Approve refund of ${draft.amount:.2f} for {draft.order_id}?", draft=draft),
            HumanDecision,
        )

    @response_handler
    async def on_decision(
        self,
        original_request: ApprovalRequest,
        decision: HumanDecision,
        ctx: WorkflowContext[RefundDraft, str],
    ) -> None:
        # Runs when the human's answer is delivered - possibly days later, in another process.
        if decision.approved:
            print(green(f"     👍 [gate] approved by {decision.reviewer}"))
            await ctx.send_message(original_request.draft)
        else:
            print(red(f"     👎 [gate] rejected by {decision.reviewer}"))
            await ctx.yield_output(
                f"Refund for {original_request.draft.order_id} REJECTED by {decision.reviewer}: {decision.note}"
            )


class ExecuteRefund(Executor):
    # ⚠️ Don't name a handler `execute` (or `run`) - that would override Executor.execute().
    @handler
    async def issue_refund(self, draft: RefundDraft, ctx: WorkflowContext[Never, str]) -> None:
        print(green(f"     💸 [execute] issuing ${draft.amount:.2f} to the original payment method"))
        await ctx.yield_output(f"Refund of ${draft.amount:.2f} for {draft.order_id} APPROVED and issued.")


def build_workflow(storage: FileCheckpointStorage):
    """Build a fresh workflow instance. Called again after the simulated restart."""
    drafter, auto, gate, execute = RefundDrafter(), AutoRefund(id="auto_refund"), ApprovalGate(), ExecuteRefund(id="execute")
    return (
        WorkflowBuilder(name=WORKFLOW_NAME, start_executor=drafter, checkpoint_storage=storage)
        .add_switch_case_edge_group(
            drafter,
            [Case(condition=lambda d: d.amount > AUTO_APPROVE_LIMIT, target=gate), Default(target=auto)],
        )
        .add_edge(gate, execute)
        .build()
    )


async def main() -> None:
    banner(
        "DAY 2 - DEMO 13: Checkpointing & Human-in-the-Loop",
        "Pause for approval, survive a restart, resume from disk.",
    )
    explain(
        """
        |  RefundDrafter (AI) ──amount <= $100──> AutoRefund
        |                     └─amount  > $100──> ApprovalGate ──🧑 human──> ExecuteRefund
        """
    )
    shutil.rmtree(CHECKPOINT_DIR, ignore_errors=True)  # start clean every run
    storage = FileCheckpointStorage(CHECKPOINT_DIR)
    info("Checkpoint storage", f"FileCheckpointStorage('{CHECKPOINT_DIR.name}/')")
    pause()

    # -------------------------------------------------------------------------
    step("Small refund -> automatic path")
    workflow = build_workflow(storage)
    request = "Please refund $25 for order ORD-209, the item arrived scratched."
    user_says(request)
    result = await workflow.run(request)
    agent_says("Workflow", result.get_outputs()[0])
    pause()

    # -------------------------------------------------------------------------
    step("Large refund -> the workflow PAUSES for a human")
    code(
        """
        await ctx.request_info(ApprovalRequest(...), HumanDecision)   # inside ApprovalGate
        ...
        async for event in workflow.run(request, stream=True):
            if event.type == "request_info": ...                     # show it to a human
        """
    )
    request = "Customer wants a refund of $450 for order ORD-104 because the laptop arrived broken."
    user_says(request)
    pending_request_id = None
    async for event in workflow.run(request, stream=True):
        if event.type == "request_info":
            pending_request_id = event.request_id
            print(cyan(f"     📨 request_info event: id={event.request_id[:8]}...  data={event.data.question}"))
        elif event.type == "status":
            print(dim(f"     workflow status -> {event.state}"))
    info("Pending request id", pending_request_id)

    files = sorted(CHECKPOINT_DIR.glob("*.json"))
    info("Checkpoint files on disk", len(files))
    for f in files[-3:]:
        print(dim(f"       {f.name}  ({f.stat().st_size:,} bytes)"))
    explain(
        "\nThe workflow is IDLE, waiting. Nothing is running. Its full state is on disk - "
        "it could wait seconds or days."
    )
    pause("Press Enter to simulate a server crash / redeploy...")

    # -------------------------------------------------------------------------
    step("💥 Simulated restart")
    del workflow
    print(red("     The workflow object is gone. Only the files in .checkpoints/ survive."))
    explain(
        """
        In production: an approval UI lists pending requests (from your DB/checkpoints), a manager
        clicks Approve/Reject, and your API resumes the workflow - on whatever server gets the call.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("YOU are the approver - resume a NEW workflow instance from disk")
    new_storage = FileCheckpointStorage(CHECKPOINT_DIR)
    new_workflow = build_workflow(new_storage)
    checkpoints = await new_storage.list_checkpoints(workflow_name=WORKFLOW_NAME)
    waiting = [c for c in checkpoints if c.pending_request_info_events]
    latest = max(waiting, key=lambda c: c.timestamp)
    request_id, pending_event = next(iter(latest.pending_request_info_events.items()))
    approval_request: ApprovalRequest = pending_event.data

    print(cyan("\n  ┌─ 📥 APPROVAL INBOX " + "─" * 60))
    print(cyan("  │ ") + bold(approval_request.question))
    print(cyan("  │ ") + f"reason: {approval_request.draft.reason}")
    print(cyan("  │ ") + dim(f"checkpoint {latest.checkpoint_id[:8]}..., saved {latest.timestamp}"))
    print(cyan("  └" + "─" * 80))

    answer = ask("Approve this refund? [y/n]: ", default="y").lower()
    approved = answer.startswith("y")
    note = "" if approved else ask("Reason for rejection: ", default="Damage not verified")
    decision = HumanDecision(approved=approved, reviewer="workshop-participant", note=note)

    code(
        """
        result = await new_workflow.run(checkpoint_id=latest.checkpoint_id,
                                        responses={request_id: decision})
        """
    )
    result = await new_workflow.run(checkpoint_id=latest.checkpoint_id, responses={request_id: decision})
    agent_says("Workflow (resumed)", result.get_outputs()[0])
    explain("\nNotice: the RefundDrafter did NOT run again - no repeated LLM call, no duplicate work.")
    pause()

    # -------------------------------------------------------------------------
    step("Checkpoint history - time-travel debugging")
    explain("Every superstep left a checkpoint. You could restore ANY of them to replay or debug:")
    history = sorted(await new_storage.list_checkpoints(workflow_name=WORKFLOW_NAME), key=lambda c: c.timestamp)
    for c in history:
        if c.iteration_count == 0:
            print(cyan("     ── new workflow run ──"))
        pending = red(" <- waiting for human") if c.pending_request_info_events else ""
        print(f"     {c.timestamp[11:23]}  superstep={c.iteration_count}  id={c.checkpoint_id[:8]}{pending}")
    explain(
        """

        Agent-level HITL also exists: @tool(approval_mode="always_require") makes the agent return
        an approval request (response.user_input_requests) before running a risky tool.
        """
    )

    takeaways(
        [
            "ctx.request_info(request, ResponseType) pauses a workflow and emits a request_info event.",
            "@response_handler receives the human's answer - even in a different process, days later.",
            "Checkpoint storage saves state at every superstep: crash recovery, long waits, time travel.",
            "Resume with workflow.run(checkpoint_id=..., responses={request_id: answer}).",
            "Give workflows a stable name and register custom types with register_checkpoint_type().",
            "Use deterministic thresholds (code) to decide WHEN a human is required - not the LLM.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())

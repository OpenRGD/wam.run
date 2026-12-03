"""Opt-in budget gate for new synthetic documentary transfers.
Old actual_export_trust.review remains available for exact historical replay.
This wrapper enforces byte/lexical and result limits, not OS process isolation.
"""
import transfer_budget as budget
import actual_export_trust as engine

def preflight(*, record_raw, expected_ref_raw, snapshot_raw, context_raw, export_raw,
              policy_raw, owner_statement_raw, owner_signature, reviewer_statement_raw=None,
              reviewer_signature=None, disclosure_policy_raw, **selected):
    parts=[record_raw,expected_ref_raw,snapshot_raw,context_raw,export_raw,policy_raw,
           owner_statement_raw,owner_signature,reviewer_statement_raw,reviewer_signature]
    # Check all raw sizes before the lexical scanner. External scalar inputs are bounded too.
    budget.bounded(disclosure_policy_raw,budget.MAX_DISCLOSURE_POLICY,"RESOURCE_DISCLOSURE_BYTES")
    for value in selected.values():
        budget.need(type(value) is str and len(value)<=256,"RESOURCE_SELECTION")
        try:
            budget.need(len(value.encode("utf-8"))<=1024,"RESOURCE_SELECTION")
        except UnicodeError:
            raise budget.BudgetError("RESOURCE_SELECTION") from None
    envelope=budget.inspect_envelope(parts)
    disclosure=budget.inspect_disclosure(disclosure_policy_raw)
    total=budget.combined_tokens(envelope["envelope_tokens"],disclosure["tokens"])
    return {"profile":budget.PROFILE,**envelope,"disclosure":disclosure,"total_tokens":total}

def review(**inputs):
    # No proof parsing, digest comparison or Ed25519 until resource preflight passes.
    usage=preflight(**inputs)
    result=engine.review(**inputs)
    result_bytes=engine.raw(result)
    usage["result"]=budget.inspect_result(result_bytes)
    return result,usage

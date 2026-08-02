"""宣称 G4：审计哈希链——声明→运行→结果，篡改即断链。"""
from governance.audit import AuditChain

DECL = {"version": 1, "identity": {"allowed_principals": ["ci"]}}
RUN = {"run_id": "run-1", "tasks": 100}
RESULTS = {"passed": 95, "failed": 5}


def test_chain_init_and_verify():
    chain = AuditChain.init(DECL)
    assert len(chain.genesis) == 64  # SHA-256 hex
    chain.link_run(RUN)
    chain.link_results(RESULTS)
    assert chain.verify(DECL, RUN, RESULTS)


def test_tamper_declaration_breaks():
    chain = AuditChain.init(DECL)
    chain.link_run(RUN)
    chain.link_results(RESULTS)
    chain.tamper("declaration")
    assert not chain.verify(DECL, RUN, RESULTS)


def test_tamper_run_breaks():
    chain = AuditChain.init(DECL)
    chain.link_run(RUN)
    chain.link_results(RESULTS)
    chain.tamper("run")
    assert not chain.verify(DECL, RUN, RESULTS)


def test_tamper_results_breaks():
    chain = AuditChain.init(DECL)
    chain.link_run(RUN)
    chain.link_results(RESULTS)
    chain.tamper("results")
    assert not chain.verify(DECL, RUN, RESULTS)


def test_wrong_input_breaks():
    chain = AuditChain.init(DECL)
    chain.link_run(RUN)
    chain.link_results(RESULTS)
    assert not chain.verify(DECL, {"run_id": "run-2"}, RESULTS)

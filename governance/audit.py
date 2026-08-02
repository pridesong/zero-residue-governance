"""审计哈希链（G4）：声明 → 运行 → 结果 链式可追溯，篡改即断链。"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field


def _h(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass
class AuditChain:
    """链：genesis(声明哈希) → run(运行清单哈希) → results(结果哈希)。"""

    genesis: str
    run_hash: str = field(default="")
    results_hash: str = field(default="")
    _links: list[str] = field(default_factory=list)

    @classmethod
    def init(cls, declaration: dict) -> "AuditChain":
        """G4 初始化：声明哈希为链首。"""
        g = _h(json.dumps(declaration, sort_keys=True).encode("utf-8"))
        chain = cls(genesis=g)
        chain._links = [g]
        return chain

    def link_run(self, run_manifest: dict) -> None:
        """声明 → 运行：H(prev ‖ run_manifest)。"""
        prev = self._links[-1] if self._links else self.genesis
        self.run_hash = _h((prev + json.dumps(run_manifest, sort_keys=True)).encode("utf-8"))
        self._links.append(self.run_hash)

    def link_results(self, results: dict) -> None:
        """运行 → 结果：H(prev ‖ results)。"""
        prev = self._links[-1] if self._links else self.run_hash
        self.results_hash = _h((prev + json.dumps(results, sort_keys=True)).encode("utf-8"))
        self._links.append(self.results_hash)

    def verify(self, declaration: dict, run_manifest: dict | None = None, results: dict | None = None) -> bool:
        """重放验证：给定原始输入，链必须逐环一致（篡改 → 断链）。"""
        g = _h(json.dumps(declaration, sort_keys=True).encode("utf-8"))
        if g != self.genesis:
            return False
        if run_manifest is not None:
            rh = _h((g + json.dumps(run_manifest, sort_keys=True)).encode("utf-8"))
            if rh != self.run_hash:
                return False
        if results is not None:
            prev = self.run_hash
            resh = _h((prev + json.dumps(results, sort_keys=True)).encode("utf-8"))
            if resh != self.results_hash:
                return False
        return True

    def tamper(self, component: str) -> None:
        """模拟篡改（测试用）：破坏某环。"""
        if component == "declaration":
            self.genesis = "t" * 64
        elif component == "run":
            self.run_hash = "t" * 64
        elif component == "results":
            self.results_hash = "t" * 64

"""Radial knowledge graph layout.

A deterministic ring layout is more legible than a force simulation for the
sizes a personal note collection reaches. Connected notes orbit the focused
note, indirect neighbours move outwards, and isolated notes get an outer ring.
"""

from __future__ import annotations

import math

from PySide6.QtCore import Property, QObject, Signal


class GraphService(QObject):
    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._nodes: list[dict] = []
        self._edges: list[dict] = []

    @Property("QVariantList", notify=changed)
    def nodes(self) -> list[dict]:
        return self._nodes

    @Property("QVariantList", notify=changed)
    def edges(self) -> list[dict]:
        return self._edges

    def update(self, data: dict, focus_id: int = 0) -> None:
        raw_nodes = list(data.get("nodes", []))
        raw_edges = list(data.get("edges", []))
        if not raw_nodes:
            self._nodes, self._edges = [], []
            self.changed.emit()
            return

        ids = [int(node["id"]) for node in raw_nodes]
        titles = {int(node["id"]): str(node["title"]) for node in raw_nodes}
        adjacency: dict[int, set[int]] = {node_id: set() for node_id in ids}
        edges: list[tuple[int, int]] = []
        for edge in raw_edges:
            source, target = int(edge["source"]), int(edge["target"])
            if source in adjacency and target in adjacency and source != target:
                if target not in adjacency[source]:
                    adjacency[source].add(target)
                    adjacency[target].add(source)
                    edges.append((source, target))

        focus = int(focus_id) if int(focus_id) in adjacency else max(
            ids, key=lambda node_id: (len(adjacency[node_id]), -ids.index(node_id))
        )

        # Breadth-first rings around the focused note.
        rings: list[list[int]] = [[focus]]
        visited = {focus}
        current = [focus]
        while current:
            following: list[int] = []
            for node_id in current:
                for neighbour in sorted(adjacency[node_id]):
                    if neighbour not in visited:
                        visited.add(neighbour)
                        following.append(neighbour)
            if following:
                rings.append(following)
            current = following
        remaining = [node_id for node_id in ids if node_id not in visited]
        if remaining:
            rings.append(remaining)

        positions: dict[int, tuple[float, float]] = {focus: (0.5, 0.5)}
        for ring_index, ring in enumerate(rings[1:], start=1):
            count = len(ring)
            radius = min(0.43, 0.16 + ring_index * 0.085 + count * 0.006)
            start_angle = -math.pi / 2 + (ring_index - 1) * 0.45
            for slot, node_id in enumerate(ring):
                angle = start_angle + (2 * math.pi * slot) / max(1, count)
                wobble = (((node_id * 37) % 9) - 4) * 0.004
                positions[node_id] = (
                    0.5 + (radius + wobble) * math.cos(angle),
                    0.5 + (radius + wobble) * math.sin(angle),
                )

        nodes = []
        for node in raw_nodes:
            node_id = int(node["id"])
            x, y = positions[node_id]
            nodes.append(
                {
                    "id": node_id,
                    "title": titles[node_id],
                    "degree": len(adjacency[node_id]),
                    "x": min(0.94, max(0.06, x)),
                    "y": min(0.92, max(0.08, y)),
                    "focus": node_id == focus,
                }
            )

        self._nodes = nodes
        self._edges = [{"source": source, "target": target} for source, target in edges]
        self.changed.emit()

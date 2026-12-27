import { useState, useMemo } from "react";

import {
  ReactFlow,
  Background,
  Controls,
  Handle,
  Position,
  MarkerType,
} from "@xyflow/react";

import "@xyflow/react/dist/style.css";

import { Network, Code2 } from "lucide-react";

const STATUS = {
  added: { label: "Added", color: "#22c55e" },
  deleted: { label: "Deleted", color: "#ef4444" },
  modified: { label: "Modified", color: "#8b5cf6" },
  direct: { label: "Direct Impact", color: "#fb923c" },
  indirect: { label: "Indirect Impact", color: "#22d3ee" },
  unaffected: { label: "No Detected Impact", color: "#64748b" },
};

function getStatus(node) {
  if (["added", "modified", "deleted"].includes(node.status)) {
    return node.status;
  }

  if (node.distance === 1) return "direct";
  if (node.distance > 1) return "indirect";

  if (["direct", "indirect"].includes(node.status)) {
    return node.status;
  }

  return "unaffected";
}

function getName(node) {
  return String(
    node.qualified_name ?? node.name ?? node.id
  ).split("::").at(-1);
}

function getPath(node) {
  return node.file_path ?? "";
}

function getDepth(node) {
  const status = getStatus(node);

  if (["added", "modified", "deleted"].includes(status)) {
    return 0;
  }

  return node.distance ?? null;
}

function FunctionNode({ data }) {
  const config = STATUS[data.status];

  return (
    <div
      className="rounded-xl p-3"
      style={{
        width: 250,
        height: 120,
        background: "#121827",
        border: `1px solid ${config.color}`,
        color: "#f8fafc",
      }}
    >
      <Handle
        type="target"
        position={Position.Left}
        style={{ background: config.color }}
      />

      <div
        className="mb-2 text-xs font-semibold"
        style={{ color: config.color }}
      >
        {config.label}
      </div>

      <div className="flex items-center gap-2">
        <Code2
          size={16}
          color={config.color}
          className="shrink-0"
        />

        <code
          className="truncate text-sm"
          title={data.name}
        >
          {data.name}
        </code>
      </div>

      <p
        className="mt-2 truncate text-xs text-slate-400"
        title={data.filePath}
      >
        {data.filePath.split("/").at(-1)}
      </p>

      <p className="mt-2 text-xs text-slate-400">
        Lines {data.startLine ?? "?"}–{data.endLine ?? "?"}

        {data.distance > 0 && (
          <span style={{ color: config.color }}>
            {" · "}Depth {data.distance}
          </span>
        )}
      </p>

      <Handle
        type="source"
        position={Position.Right}
        style={{ background: config.color }}
      />
    </div>
  );
}

const nodeTypes = {
  functionNode: FunctionNode,
};

function createLayout(nodes, showAll) {
  const positions = new Map();

  if (showAll) {
    // Compact grid for repository-wide visualization.
    const columns = Math.max(
      1,
      Math.ceil(Math.sqrt(nodes.length))
    );

    nodes.forEach((node, index) => {
      positions.set(node.id, {
        x: (index % columns) * 330,
        y: Math.floor(index / columns) * 180,
      });
    });
  } else {
    // Arrange impacted functions by propagation depth.
    const levels = new Map();

    nodes.forEach((node) => {
      const level = getDepth(node) ?? 0;

      if (!levels.has(level)) {
        levels.set(level, []);
      }

      levels.get(level).push(node);
    });

    let column = 0;

    [...levels.entries()]
      .sort(([a], [b]) => a - b)
      .forEach(([, group]) => {
        const rowsPerColumn = Math.max(
          4,
          Math.ceil(Math.sqrt(group.length))
        );

        group.forEach((node, index) => {
          positions.set(node.id, {
            x:
              (column +
                Math.floor(index / rowsPerColumn)) *
              330,

            y: (index % rowsPerColumn) * 180,
          });
        });

        column += Math.ceil(
          group.length / rowsPerColumn
        );
      });
  }

  return nodes.map((node) => ({
    id: node.id,
    type: "functionNode",
    position: positions.get(node.id),
    data: {
      name: getName(node),
      filePath: getPath(node),
      status: getStatus(node),
      distance: node.distance,
      startLine: node.start_line,
      endLine: node.end_line,
    },
  }));
}

export default function DependencyGraph({ graph }) {
  const [revision, setRevision] = useState("new");
  const [direction, setDirection] = useState("impact");
  const [showAll, setShowAll] = useState(false);
  const [selectedId, setSelectedId] = useState(null);

  const currentGraph = graph?.[revision];

  const result = useMemo(() => {
    const allNodes = currentGraph?.nodes ?? [];
    const allEdges = currentGraph?.edges ?? [];

    const impacted = allNodes.filter(
      (node) => getStatus(node) !== "unaffected"
    );

    const remaining = allNodes.filter(
      (node) => getStatus(node) === "unaffected"
    );

    const candidates = showAll
      ? [...impacted, ...remaining]
      : impacted;

    // Limit the rendered graph for large repositories.
    const visible = candidates.slice(0, 250);

    const nodeMap = new Map(
      allNodes.map((node) => [node.id, node])
    );

    const visibleIds = new Set(
      visible.map((node) => node.id)
    );

    const nodes = createLayout(visible, showAll);

    const edges = allEdges
      .filter(
        (edge) =>
          visibleIds.has(edge.source) &&
          visibleIds.has(edge.target)
      )
      .map((edge) => {
        const source =
          direction === "impact"
            ? edge.target
            : edge.source;

        const target =
          direction === "impact"
            ? edge.source
            : edge.target;

        const sourceNode = nodeMap.get(source);
        const targetNode = nodeMap.get(target);

        const crossFile =
          getPath(sourceNode) !== getPath(targetNode);

        const sourceDepth = getDepth(sourceNode);
        const targetDepth = getDepth(targetNode);

        const isImpact =
          direction === "impact" &&
          sourceDepth !== null &&
          targetDepth === sourceDepth + 1;

        const color = isImpact
          ? STATUS[getStatus(targetNode)].color
          : crossFile
            ? "#a78bfa"
            : "#64748b";

        return {
          id: JSON.stringify([source, target]),
          source,
          target,
          animated: isImpact,
          type: "smoothstep",

          style: {
            stroke: color,
            strokeWidth: isImpact ? 2.5 : 1.5,
            strokeDasharray: crossFile ? "6 4" : undefined,
          },

          markerEnd: {
            type: MarkerType.ArrowClosed,
            color,
          },
        };
      });

    const crossFileCount = allEdges.filter((edge) => {
      const source = nodeMap.get(edge.source);
      const target = nodeMap.get(edge.target);

      return (
        source &&
        target &&
        getPath(source) !== getPath(target)
      );
    }).length;

    return {
      nodes,
      edges,
      allNodes,
      allEdges,
      crossFileCount,
    };
  }, [currentGraph, direction, showAll]);

  const selectedNode = result.nodes.find(
    (node) => node.id === selectedId
  );

  const buttonStyle = (active) =>
    `rounded-lg px-4 py-2 text-sm transition ${
      active
        ? "bg-violet-500/20 text-violet-400"
        : "text-slate-400 hover:bg-white/5"
    }`;

  if (!currentGraph) {
    return (
      <div className="glass-panel p-10 text-center">
        <Network
          size={40}
          className="mx-auto mb-4 text-violet-400"
        />

        <h3 className="font-semibold">
          No dependency graph available
        </h3>

        <p className="mt-2 text-sm text-slate-400">
          Run a repository analysis first.
        </p>
      </div>
    );
  }

  const summary = currentGraph.summary ?? {};

  return (
    <div className="glass-panel overflow-hidden">

      {/* Header */}

      <div className="border-b border-white/10 p-6">
        <div className="flex items-center gap-3">
          <Network
            size={24}
            className="text-violet-400"
          />

          <div>
            <h2 className="text-xl font-semibold">
              Dependency Intelligence
            </h2>

            <p className="text-sm text-slate-400">
              Explore repository-wide function dependencies.
            </p>
          </div>
        </div>

        {/* Graph controls */}

        <div className="mt-6 flex flex-wrap gap-3">
          <div className="flex rounded-xl border border-white/10 p-1">
            <button
              className={buttonStyle(revision === "old")}
              onClick={() => {
                setRevision("old");
                setSelectedId(null);
              }}
            >
              Base
            </button>

            <button
              className={buttonStyle(revision === "new")}
              onClick={() => {
                setRevision("new");
                setSelectedId(null);
              }}
            >
              Target
            </button>
          </div>

          <div className="flex rounded-xl border border-white/10 p-1">
            <button
              className={buttonStyle(direction === "impact")}
              onClick={() => setDirection("impact")}
            >
              Impact Propagation
            </button>

            <button
              className={buttonStyle(direction === "calls")}
              onClick={() => setDirection("calls")}
            >
              Function Calls
            </button>
          </div>

          <div className="flex rounded-xl border border-white/10 p-1">
            <button
              className={buttonStyle(!showAll)}
              onClick={() => setShowAll(false)}
            >
              Impact Only
            </button>

            <button
              className={buttonStyle(showAll)}
              onClick={() => setShowAll(true)}
            >
              All Functions
            </button>
          </div>
        </div>

        <p className="mt-4 text-xs text-slate-400">
          Showing {result.nodes.length} of{" "}
          {result.allNodes.length} functions.
          Maximum 250 visible nodes.
        </p>

        {/* Legend */}

        <div className="mt-4 flex flex-wrap gap-4">
          {Object.entries(STATUS).map(([key, config]) => (
            <div
              key={key}
              className="flex items-center gap-2"
            >
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ background: config.color }}
              />

              <span className="text-xs text-slate-400">
                {config.label}
              </span>
            </div>
          ))}
        </div>

        <p className="mt-3 text-xs text-slate-400">
          Dashed connections indicate cross-file dependencies.
        </p>
      </div>

      {/* Interactive graph */}

      <div className="h-[500px] md:h-[600px]">
        {result.nodes.length === 0 ? (
          <div className="flex h-full items-center justify-center p-6 text-center text-slate-400">
            No changed or affected functions detected.
            Select All Functions to explore the repository.
          </div>
        ) : (
          <ReactFlow
            key={`${revision}-${direction}-${showAll}`}
            nodes={result.nodes}
            edges={result.edges}
            nodeTypes={nodeTypes}
            onNodeClick={(_, node) => setSelectedId(node.id)}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            minZoom={0.1}
            maxZoom={2}
            nodesDraggable={false}
            nodesConnectable={false}
            zoomOnScroll={false}
            panOnScroll={false}
            preventScrolling={false}
            zoomOnPinch={true}
            zoomOnDoubleClick={false}
            panOnDrag={true}
            deleteKeyCode={null}
            deleteKeyCode={null}
            colorMode="dark"
          >
            <Background
              gap={22}
              size={1}
              color="#334155"
            />

            <Controls
              position="top-right"
              showInteractive={false}
            />
          </ReactFlow>
        )}
      </div>

      {/* Selected function details */}

      {selectedNode && (
        <div className="space-y-2 border-t border-white/10 p-6">
          <h3 className="font-semibold">
            Selected Function
          </h3>

          <code className="break-all text-sm text-violet-400">
            {selectedNode.data.name}
          </code>

          <p className="break-all text-sm text-slate-400">
            {selectedNode.data.filePath}
          </p>

          <p className="text-xs text-slate-400">
            Lines {selectedNode.data.startLine}–
            {selectedNode.data.endLine}
          </p>
        </div>
      )}

      {/* Repository statistics */}

      <div className="grid grid-cols-2 gap-4 border-t border-white/10 p-6 lg:grid-cols-5">
        {[
          ["Functions", summary.total_nodes ?? result.allNodes.length],
          ["Connections", summary.total_edges ?? result.allEdges.length],
          ["Cross-file", result.crossFileCount],
          ["Total Calls", summary.total_calls ?? "—"],
          ["Unresolved Calls", summary.unresolved_calls ?? "—"],
        ].map(([label, value]) => (
          <div key={label}>
            <p className="text-xs text-slate-400">
              {label}
            </p>

            <p className="mt-1 text-2xl font-semibold">
              {value}
            </p>
          </div>
        ))}
      </div>

      <div className="border-t border-white/10 p-4 text-xs text-slate-400">
        Static dependency analysis identifies potential impact
        paths, not guaranteed runtime behavior.
      </div>
    </div>
  );
}
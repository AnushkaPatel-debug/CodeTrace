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

import {
  Network,
  Code2,
  GitBranch,
} from "lucide-react";

// Colors for different function statuses
const statusConfig = {
  added: {
    label: "Added",
    color: "#22c55e",
  },
  deleted: {
    label: "Deleted",
    color: "#ef4444",
  },
  modified: {
    label: "Modified",
    color: "#8b5cf6",
  },
  direct: {
    label: "Direct Impact",
    color: "#fb923c",
  },
  indirect: {
    label: "Indirect Impact",
    color: "#22d3ee",
  },
  unaffected: {
    label: "Unaffected",
    color: "#2dd4bf",
  },
};

// Custom visual representation of a function
function FunctionNode({ data }) {
    const config = statusConfig[data.status]
      || statusConfig.unaffected;
  
    return (
      <div
        className="relative rounded-xl p-4"
        style={{
          width: 220,
          background: "#121827",
          border: `1px solid ${config.color}`,
          boxShadow: `0 0 20px ${config.color}20`,
        }}
      >
        {/* Incoming connection */}
        <Handle
          type="target"
          position={Position.Left}
          style={{ background: config.color }}
        />
  
        {/* Function status */}
        <div
          className="mb-2 text-xs font-semibold uppercase"
          style={{ color: config.color }}
        >
          {config.label}
        </div>
  
        {/* Actual function name */}
        <div className="flex items-center gap-2">
          <Code2
            size={16}
            color={config.color}
          />
  
          <span
            className="font-mono text-sm break-all"
            style={{ color: "#f8fafc" }}
          >
            {data.name}()
          </span>
        </div>
  
        {/* Source code metadata */}
        <div
          className="mt-2 text-xs"
          style={{ color: "#94a3b8" }}
        >
          Lines {data.startLine}–{data.endLine}
        </div>
  
        {/* Impact distance */}
        {data.distance != null && (
          <div
            className="mt-1 text-xs"
            style={{ color: config.color }}
          >
            Impact depth: {data.distance}
          </div>
        )}
  
        {/* Outgoing connection */}
        <Handle
          type="source"
          position={Position.Right}
          style={{ background: config.color }}
        />
      </div>
    );
  }
  
  // Register our custom node type
  const nodeTypes = {
    functionNode: FunctionNode,
  };

  // Automatically position functions based on impact depth
  function createNodes(graph) {
    const columns = {};
  
    // Find the maximum impact propagation depth
    const maxDepth = graph.nodes.reduce((max, node) => {
      return Math.max(max, node.distance ?? 0);
    }, 0);
  
    // Reserve a separate column for unaffected functions
    const unaffectedColumn = maxDepth + 1;
  
    return graph.nodes.map((node) => {
      let level;
  
      // Changed functions occupy the first column
      if (
        ["added", "deleted", "modified"].includes(node.status)
      ) {
        level = 0;
      } else if (node.distance != null) {
        // Affected functions are arranged by impact depth
        level = node.distance;
      } else {
        // Unaffected functions occupy a separate column
        level = unaffectedColumn;
      }
  
      // Count nodes already placed in this column
      const row = columns[level] || 0;
      columns[level] = row + 1;
  
      return {
        id: node.id,
        type: "functionNode",
  
        position: {
          x: level * 340,
          y: row * 180 + (level % 2) * 80,
        },
  
        data: {
          name: node.qualified_name,
          status: node.status,
          distance: node.distance,
          startLine: node.start_line,
          endLine: node.end_line,
        },
      };
    });
  }
  // Convert backend dependencies into React Flow edges
function createEdges(graph, direction) {
    const nodeMap = new Map(
      graph.nodes.map((node) => [node.id, node])
    );
  
    return graph.edges.map((edge) => {
      // Reverse dependency direction for impact visualization
      const source =
        direction === "impact" ? edge.target : edge.source;
  
      const target =
        direction === "impact" ? edge.source : edge.target;
  
      const targetNode = nodeMap.get(target);
  
      const config =
        statusConfig[targetNode?.status] ||
        statusConfig.unaffected;
  
      // Highlight detected impact propagation paths
      const sourceNode = nodeMap.get(source);
  
      const sourceDepth =
        ["added", "deleted", "modified"].includes(
          sourceNode?.status
        )
          ? 0
          : sourceNode?.distance;
  
      const isImpact =
        direction === "impact" &&
        sourceDepth != null &&
        targetNode?.distance === sourceDepth + 1;
  
      const color = isImpact
        ? config.color
        : "#64748b";
  
      return {
        id: JSON.stringify([source, target]),
  
        source,
        target,
  
        // Curved Bezier connections
        type: "default",
  
        animated: isImpact,
  
        style: {
          stroke: color,
          strokeWidth: isImpact ? 2.5 : 1.5,
          strokeDasharray: isImpact ? "6 4" : undefined,
        },
  
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color,
        },
  
        data: {
          callCount: edge.call_count,
          lines: edge.lines,
        },
      };
    });
  }
  export default function DependencyGraph({ graph }) {

    // Select the Git revision
    const [revision, setRevision] = useState("new");
  
    // Select the direction of connections
    const [direction, setDirection] = useState("impact");
  
    // Retrieve the selected revision graph
    const selectedGraph = graph?.[revision];
  
    // Generate nodes only when graph data changes
    const nodes = useMemo(() => {
      if (!selectedGraph) return [];
  
      return createNodes(selectedGraph);
    }, [selectedGraph]);
  
    // Generate edges when graph or direction changes
    const edges = useMemo(() => {
      if (!selectedGraph) return [];
  
      return createEdges(selectedGraph, direction);
    }, [selectedGraph, direction]);
  
    // Handle missing analysis data
    if (!selectedGraph) {
      return (
        <div className="glass-panel p-10 text-center">
          <Network
            size={40}
            className="mx-auto mb-4 text-violet-400"
          />
  
          <h3 className="text-lg font-semibold">
            No dependency graph available
          </h3>
  
          <p className="mt-2 text-sm text-slate-400">
            Run an analysis to visualize your dependencies.
          </p>
        </div>
      );
    }
  
    const summary = selectedGraph.summary;
  
    const buttonStyle = (active) =>
      `rounded-lg px-4 py-2 text-sm transition ${
        active
          ? "bg-violet-500/20 text-violet-400"
          : "text-slate-400 hover:bg-white/5"
      }`;
  
    return (
      <div className="glass-panel overflow-hidden">
  
        {/* Graph header */}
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
  
              <p className="mt-1 text-sm text-slate-400">
                Explore actual function dependencies
                and change propagation.
              </p>
            </div>
          </div>
  
          {/* Revision and direction controls */}
          <div className="mt-6 flex flex-wrap gap-4">
  
            <div className="flex items-center gap-1
                            rounded-xl border border-white/10 p-1">
  
              <button
                className={buttonStyle(revision === "old")}
                onClick={() => setRevision("old")}
              >
                Original
              </button>
  
              <button
                className={buttonStyle(revision === "new")}
                onClick={() => setRevision("new")}
              >
                Modified
              </button>
  
            </div>
  
            <div className="flex items-center gap-1
                            rounded-xl border border-white/10 p-1">
  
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
  
          </div>
  
          {/* Function status legend */}
          <div className="mt-5 flex flex-wrap gap-4">
            {Object.entries(statusConfig).map(
              ([status, config]) => (
                <div
                  key={status}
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
              )
            )}
          </div>
  
        </div>
  
        {/* Interactive graph canvas */}
        <div className="h-[500px] md:h-[600px]">
  
          {nodes.length === 0 ? (
            <div className="flex h-full items-center
                            justify-center text-slate-400">
              No functions exist in this revision.
            </div>
          ) : (
            <ReactFlow
              key={`${revision}-${direction}`}
              defaultNodes={nodes}
              defaultEdges={edges}
              nodeTypes={nodeTypes}
  
              fitView
              fitViewOptions={{ padding: 0.2 }}
  
              minZoom={0.1}
              maxZoom={2}
  
              nodesDraggable={true}
              nodesConnectable={false}
  
              zoomOnScroll={false}
              panOnScroll={false}
              preventScrolling={false}
              zoomOnPinch={true}
              panOnDrag={true}
              zoomOnDoubleClick={false}
  
              deleteKeyCode={null}
              colorMode="dark"
            >
  
              <Background
                gap={22}
                size={1}
                color="#334155"
              />
  <Controls
  showInteractive={false}
  position="top-right"
/>
              
  
            </ReactFlow>
          )}
  
        </div>
  
        {/* Actual backend graph statistics */}
        <div className="grid grid-cols-2 gap-4
                        border-t border-white/10 p-6
                        md:grid-cols-4">
  
          {[
            ["Functions", summary.total_nodes],
            ["Connections", summary.total_edges],
            ["Total Calls", summary.total_calls],
            ["Unresolved Calls", summary.unresolved_calls],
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
  
        {/* Analysis limitation */}
        <div className="border-t border-white/10
                        px-6 py-4 text-xs text-slate-400">
  
          Based on static Python dependency analysis.
          Unresolved calls are excluded from graph connections.
  
        </div>
  
      </div>
    );
  }
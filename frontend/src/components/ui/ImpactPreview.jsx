import {
    ReactFlow,
    Background,
    Controls,
    Handle,
    Position,
    MarkerType,
  } from "@xyflow/react";
  
  import "@xyflow/react/dist/style.css";
  
  import { GitBranch, Code2 } from "lucide-react";
  
  // Custom function node
  function FunctionNode({ data }) {
    return (
      <div
        className="min-w-[190px] rounded-2xl border p-4"
        style={{
          background: "#111827",
          borderColor: data.color,
          boxShadow: `0 0 25px ${data.color}20`,
        }}
      >
        {/* Incoming connection */}
        {data.incoming && (
          <Handle
            type="target"
            position={Position.Left}
            style={{ background: data.color }}
          />
        )}
  
        {/* Function status */}
        <div
          className="mb-3 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-wider"
          style={{ color: data.color }}
        >
          <span
            className="h-2 w-2 rounded-full"
            style={{ background: data.color }}
          />
  
          {data.status}
        </div>
  
        {/* Function name */}
        <div className="flex items-center gap-2">
          <Code2 size={18} color={data.color} />
  
          <code className="text-sm font-semibold text-white">
            {data.name}
          </code>
        </div>
  
        {/* Function description */}
        <p className="mt-2 text-xs text-slate-400">
          {data.description}
        </p>
  
        {/* Outgoing connection */}
        {data.outgoing && (
          <Handle
            type="source"
            position={Position.Right}
            style={{ background: data.color }}
          />
        )}
      </div>
    );
  }
  
  // Register custom node design
  const nodeTypes = {
    functionNode: FunctionNode,
  };
  
  // Demo function positions and information
  const nodes = [
    {
      id: "payment",
      type: "functionNode",
      position: { x: 0, y: 150 },
      data: {
        name: "payment()",
        status: "Modified",
        description: "Source of change",
        color: "#a78bfa",
        outgoing: true,
      },
    },
    {
      id: "checkout",
      type: "functionNode",
      position: { x: 300, y: 0 },
      data: {
        name: "checkout()",
        status: "Direct Impact",
        description: "Dependency depth 1",
        color: "#fb923c",
        incoming: true,
        outgoing: true,
      },
    },
    {
      id: "place_order",
      type: "functionNode",
      position: { x: 600, y: 180 },
      data: {
        name: "place_order()",
        status: "Indirect Impact",
        description: "Dependency depth 2",
        color: "#22d3ee",
        incoming: true,
      },
    },
    {
      id: "refund",
      type: "functionNode",
      position: { x: 300, y: 300 },
      data: {
        name: "refund()",
        status: "Unaffected",
        description: "No detected impact",
        color: "#2dd4bf",
      },
    },
  ];
  
  // Animated curved impact connections
  const edges = [
    {
      id: "e1",
      source: "payment",
      target: "checkout",
      type: "default",
      animated: true,
      style: {
        stroke: "#a78bfa",
        strokeWidth: 2.5,
        filter: "drop-shadow(0 0 5px #8b5cf6)",
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: "#a78bfa",
      },
    },
    {
      id: "e2",
      source: "checkout",
      target: "place_order",
      type: "default",
      animated: true,
      style: {
        stroke: "#22d3ee",
        strokeWidth: 2.5,
        filter: "drop-shadow(0 0 5px #22d3ee)",
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: "#22d3ee",
      },
    },
  ];
  
  // Graph legend
  const legend = [
    ["Modified", "#a78bfa"],
    ["Direct Impact", "#fb923c"],
    ["Indirect Impact", "#22d3ee"],
    ["Unaffected", "#2dd4bf"],
  ];
  
  export default function ImpactPreview() {
    return (
      <section
        id="demo"
        className="relative z-10 w-full"
      >
        <div className="glass-panel overflow-hidden">
  
          {/* Graph header */}
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 p-6">
  
            <div className="flex items-center gap-3">
  
              <GitBranch
                size={22}
                className="text-violet-400"
              />
  
              <div>
                <h2 className="font-semibold">
                  Dependency Intelligence
                </h2>
  
                <p className="mt-1 text-xs text-slate-400">
                  Visualize how changes propagate
                </p>
              </div>
  
            </div>
  
            <span className="rounded-full bg-violet-500/10 px-3 py-1 text-xs text-violet-300">
              Demo Analysis
            </span>
  
          </div>
  
          {/* Interactive graph canvas */}
          <div className="h-[450px] w-full bg-[#080b14] md:h-[520px]">
  
            <ReactFlow
              defaultNodes={nodes}
              defaultEdges={edges}
              nodeTypes={nodeTypes}
              fitView
              fitViewOptions={{ padding: 0.2 }}
              colorMode="dark"
              minZoom={0.2}
              maxZoom={2}
              nodesDraggable={true}
              nodesConnectable={false}
              zoomOnScroll={false}
              panOnScroll={false}
              preventScrolling={false}
              zoomOnPinch={true}
              panOnDrag={true}
              zoomOnDoubleClick={false}
            >
  
              {/* Background dot pattern */}
              <Background
                color="#334155"
                gap={22}
                size={1}
              />
  
              {/* Zoom and fit-view controls */}
              <Controls showInteractive={false} />
  
            </ReactFlow>
  
          </div>
  
          {/* Graph legend */}
          <div className="flex flex-wrap justify-center gap-6 border-t border-white/5 p-4">
  
            {legend.map(([label, color]) => (
              <div
                key={label}
                className="flex items-center gap-2 text-xs text-slate-400"
              >
  
                <span
                  className="h-2 w-2 rounded-full"
                  style={{ background: color }}
                />
  
                {label}
  
              </div>
            ))}
  
          </div>
  
        </div>
      </section>
    );
  }
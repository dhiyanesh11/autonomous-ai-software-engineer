import React from "react";
import { CheckCircle2, Circle, Loader2, Play, AlertCircle, Cpu } from "lucide-react";
import { useStore } from "../store";

export const LiveActivity: React.FC = () => {
  const activeAgent = useStore((state) => state.activeAgent);
  const agentStates = useStore((state) => state.agentStates);
  const planTasks = useStore((state) => state.planTasks);
  const isStreaming = useStore((state) => state.isStreaming);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "running":
        return <Loader2 size={14} className="text-yellow-500 animate-spin" />;
      case "completed":
        return <CheckCircle2 size={14} className="text-green-500 fill-green-500/10" />;
      case "failed":
        return <AlertCircle size={14} className="text-red-500" />;
      case "waiting":
        return <Play size={14} className="text-blue-500 animate-pulse" />;
      default:
        return <Circle size={14} className="text-gray-600" />;
    }
  };

  const getStatusClass = (status: string) => {
    switch (status) {
      case "running":
        return "text-yellow-500 font-semibold";
      case "completed":
        return "text-green-500";
      case "failed":
        return "text-red-500 font-semibold";
      case "waiting":
        return "text-blue-400";
      default:
        return "text-gray-500";
    }
  };

  return (
    <div className="flex flex-col h-full bg-sidebarBg border-l border-gray-800 w-80 select-none">
      {/* Section 1: Live Agent Activity */}
      <div className="p-4 border-b border-gray-800">
        <h3 className="flex items-center space-x-2 text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4">
          <Cpu size={14} />
          <span>Live Agent Status</span>
        </h3>
        <div className="space-y-3">
          {Object.entries(agentStates).map(([agent, status]) => (
            <div key={agent} className="flex items-center justify-between text-sm">
              <span className={`font-medium ${activeAgent === agent ? "text-white" : "text-gray-400"}`}>
                {agent} Agent
              </span>
              <div className="flex items-center space-x-2">
                {getStatusIcon(status)}
                <span className={`capitalize text-xs ${getStatusClass(status)}`}>
                  {status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Section 2: Progress Checklist */}
      <div className="flex-1 p-4 overflow-y-auto">
        <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4">
          Progress Checklist
        </h3>

        {planTasks.length === 0 ? (
          <div className="text-center text-xs text-gray-500 py-12">
            {isStreaming ? (
              <div className="flex flex-col items-center space-y-2">
                <Loader2 size={20} className="text-blue-500 animate-spin" />
                <span>Initializing workflow...</span>
              </div>
            ) : (
              "No checklist generated. Send a prompt to start!"
            )}
          </div>
        ) : (
          <div className="space-y-4">
            {planTasks.map((task) => (
              <div key={task.id} className="flex items-start space-x-3 text-sm">
                <div className="mt-0.5 shrink-0">
                  {task.status === "completed" && <CheckCircle2 size={16} className="text-green-500 fill-green-500/10" />}
                  {task.status === "in_progress" && <Loader2 size={16} className="text-yellow-500 animate-spin" />}
                  {task.status === "failed" && <AlertCircle size={16} className="text-red-500" />}
                  {task.status === "pending" && <Circle size={16} className="text-gray-600" />}
                </div>
                <div className="flex-1">
                  <p className={`leading-tight ${task.status === "completed" ? "text-gray-500 line-through" : "text-gray-300"}`}>
                    {task.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

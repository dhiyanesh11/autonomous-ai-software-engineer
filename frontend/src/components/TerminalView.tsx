import React, { useRef, useEffect } from "react";
import { Terminal, Trash2 } from "lucide-react";
import { useStore } from "../store";

export const TerminalView: React.FC = () => {
  const terminalOutput = useStore((state) => state.terminalOutput);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll terminal logs to bottom on new output
  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [terminalOutput]);

  const clearTerminal = () => {
    useStore.setState({ terminalOutput: [] });
  };

  return (
    <div className="flex flex-col h-full bg-black text-gray-300 font-mono text-xs border-t border-gray-800">
      <div className="flex items-center justify-between px-3 py-2 bg-sidebarBg border-b border-gray-800 select-none">
        <div className="flex items-center space-x-2 text-gray-400 font-sans font-semibold">
          <Terminal size={14} className="text-gray-400" />
          <span>Integrated Terminal</span>
        </div>
        <button
          onClick={clearTerminal}
          className="text-gray-500 hover:text-red-400 transition-colors duration-150"
          title="Clear Terminal"
        >
          <Trash2 size={14} />
        </button>
      </div>

      <div
        ref={containerRef}
        className="flex-1 p-3 overflow-y-auto space-y-1 font-mono selection:bg-gray-800"
      >
        {terminalOutput.map((line, idx) => (
          <div key={idx} className="whitespace-pre-wrap leading-relaxed">
            <span className="text-green-500 mr-2">$</span>
            {line}
          </div>
        ))}
      </div>
    </div>
  );
};

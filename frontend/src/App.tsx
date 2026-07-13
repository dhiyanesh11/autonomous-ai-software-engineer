import React, { useState, useRef, useEffect } from "react";
import { Send, Cpu, Bot, User, Loader2 } from "lucide-react";
import { useStore } from "./store";
import { FileExplorer } from "./components/FileExplorer";
import { CodeViewer } from "./components/CodeViewer";
import { TerminalView } from "./components/TerminalView";
import { LiveActivity } from "./components/LiveActivity";
import { BottomTabs } from "./components/BottomTabs";

export const App: React.FC = () => {
  const [prompt, setPrompt] = useState("");
  const chatMessages = useStore((state) => state.chatMessages);
  const sendMessage = useStore((state) => state.sendMessage);
  const isStreaming = useStore((state) => state.isStreaming);
  
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll chat conversation list to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatMessages]);

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim() || isStreaming) return;
    sendMessage(prompt.trim());
    setPrompt("");
  };

  return (
    <div className="flex flex-col h-screen w-screen bg-darkBg text-gray-200 overflow-hidden select-none">
      
      {/* Header Bar */}
      <header className="flex items-center justify-between px-4 py-3 bg-sidebarBg border-b border-gray-800">
        <div className="flex items-center space-x-3">
          <div className="p-1.5 bg-blue-600/20 text-blue-400 border border-blue-600/30 rounded-lg">
            <Cpu size={20} className="animate-pulse" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white tracking-wide leading-none m-0">
              Autonomous AI Software Engineer
            </h1>
            <span className="text-[10px] text-gray-500 font-mono">v1.0.0 Local Node</span>
          </div>
        </div>
        <div className="flex items-center space-x-2 text-xs text-gray-400">
          <div className="w-2 h-2 rounded-full bg-green-500 animate-ping" />
          <span>Local Engine Active</span>
        </div>
      </header>

      {/* Main split grid */}
      <main className="flex-1 flex overflow-hidden min-h-0">
        
        {/* Left 30%: Chat Column */}
        <section className="w-[30%] min-w-[320px] flex flex-col border-r border-gray-800 bg-sidebarBg/40">
          <div className="px-4 py-2 border-b border-gray-800/80 bg-sidebarBg/30 flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Chat Session</span>
          </div>

          {/* Conversation view scrollable */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {chatMessages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex space-x-3 max-w-[85%] ${
                  msg.sender === "user" ? "ml-auto flex-row-reverse space-x-reverse" : ""
                }`}
              >
                <div
                  className={`w-7 h-7 rounded-lg flex items-center justify-center shrink-0 border ${
                    msg.sender === "user"
                      ? "bg-gray-800 border-gray-700 text-gray-300"
                      : "bg-blue-600/10 border-blue-500/20 text-blue-400"
                  }`}
                >
                  {msg.sender === "user" ? <User size={14} /> : <Bot size={14} />}
                </div>
                <div
                  className={`p-3 rounded-lg text-sm leading-relaxed ${
                    msg.sender === "user"
                      ? "bg-blue-600 text-white rounded-tr-none"
                      : "bg-cardBg border border-gray-800 rounded-tl-none text-gray-200"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.text}</p>
                </div>
              </div>
            ))}
            <div ref={chatEndRef} />
          </div>

          {/* Input Prompt Box */}
          <form onSubmit={handleSend} className="p-3 border-t border-gray-800 bg-sidebarBg/20">
            <div className="flex items-center space-x-2 bg-cardBg border border-gray-800 rounded-lg p-1.5 focus-within:border-blue-500 transition-colors">
              <input
                type="text"
                value={prompt}
                disabled={isStreaming}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder={isStreaming ? "AI is coding..." : "Ask the AI to build or refactor code..."}
                className="flex-grow bg-transparent outline-none border-none text-sm text-white px-2 py-1 placeholder-gray-500 disabled:text-gray-500"
              />
              <button
                type="submit"
                disabled={!prompt.trim() || isStreaming}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-800 disabled:text-gray-600 transition-colors duration-150 p-2 text-white rounded-lg active:scale-95 shrink-0"
              >
                {isStreaming ? (
                  <Loader2 size={15} className="animate-spin" />
                ) : (
                  <Send size={15} />
                )}
              </button>
            </div>
          </form>
        </section>

        {/* Center 70%: Code & Workspace Split + Bottom Terminal */}
        <section className="flex-1 flex flex-col min-w-0">
          {/* Workspace split */}
          <div className="flex-1 flex min-h-0">
            {/* File Tree left pane */}
            <FileExplorer />
            {/* Monaco code viewer right pane */}
            <CodeViewer />
          </div>

          {/* Integrated terminal at the bottom */}
          <div className="h-[220px] shrink-0">
            <TerminalView />
          </div>
        </section>

        {/* Right side: Live agent status checklist */}
        <LiveActivity />

      </main>

      {/* Footer bar modular drawers */}
      <BottomTabs />
      
    </div>
  );
};
export default App;

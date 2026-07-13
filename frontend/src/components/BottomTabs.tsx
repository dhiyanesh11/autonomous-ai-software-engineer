import React, { useState, useEffect } from "react";
import { History, FileText, Database, Settings as SettingsIcon, ChevronUp, ChevronDown, CheckCircle, Sliders } from "lucide-react";
import { useStore } from "../store";

export const BottomTabs: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<"history" | "logs" | "memory" | "settings">("history");

  const historyList = useStore((state) => state.historyList);
  const fetchHistory = useStore((state) => state.fetchHistory);
  
  const logsList = useStore((state) => state.logsList);
  const retrievedMemories = useStore((state) => state.retrievedMemories);
  
  const settings = useStore((state) => state.settings);
  const fetchSettings = useStore((state) => state.fetchSettings);
  const saveSettings = useStore((state) => state.saveSettings);

  // Form states for settings
  const [model, setModel] = useState("qwen2.5-coder:7b");
  const [apiKey, setApiKey] = useState("");
  const [temp, setTemp] = useState(0.2);
  const [maxTokens, setMaxTokens] = useState(4096);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    fetchHistory();
    fetchSettings();
  }, [fetchHistory, fetchSettings]);

  useEffect(() => {
    if (settings) {
      setModel(settings.MODEL);
      setApiKey(settings.OPENROUTER_API_KEY);
      setTemp(parseFloat(settings.TEMPERATURE) || 0.2);
      setMaxTokens(parseInt(settings.MAX_TOKENS) || 4096);
    }
  }, [settings]);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    const ok = await saveSettings({
      MODEL: model,
      OPENROUTER_API_KEY: apiKey,
      TEMPERATURE: temp.toString(),
      MAX_TOKENS: maxTokens.toString(),
    });
    if (ok) {
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    }
  };

  const getAgentColor = (agent: string) => {
    switch (agent) {
      case "Planner": return "bg-blue-900/40 text-blue-300 border-blue-800";
      case "Executor": return "bg-green-900/40 text-green-300 border-green-800";
      case "Debugger": return "bg-red-900/40 text-red-300 border-red-800";
      case "Reviewer": return "bg-yellow-900/40 text-yellow-300 border-yellow-800";
      case "Memory": return "bg-teal-900/40 text-teal-300 border-teal-800";
      case "Manager": return "bg-purple-900/40 text-purple-300 border-purple-800";
      default: return "bg-gray-800 text-gray-400 border-gray-700";
    }
  };

  return (
    <div className="flex flex-col bg-sidebarBg border-t border-gray-800 text-sm">
      {/* Tab Menu Header */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-800 select-none">
        <div className="flex space-x-4">
          <button
            onClick={() => { setActiveTab("history"); setIsOpen(true); }}
            className={`flex items-center space-x-2 pb-1 border-b-2 transition-all ${
              activeTab === "history" && isOpen ? "border-blue-500 text-white font-medium" : "border-transparent text-gray-400 hover:text-white"
            }`}
          >
            <History size={14} />
            <span>Task History</span>
          </button>
          <button
            onClick={() => { setActiveTab("logs"); setIsOpen(true); }}
            className={`flex items-center space-x-2 pb-1 border-b-2 transition-all ${
              activeTab === "logs" && isOpen ? "border-blue-500 text-white font-medium" : "border-transparent text-gray-400 hover:text-white"
            }`}
          >
            <FileText size={14} />
            <span>Developer Logs</span>
          </button>
          <button
            onClick={() => { setActiveTab("memory"); setIsOpen(true); }}
            className={`flex items-center space-x-2 pb-1 border-b-2 transition-all ${
              activeTab === "memory" && isOpen ? "border-blue-500 text-white font-medium" : "border-transparent text-gray-400 hover:text-white"
            }`}
          >
            <Database size={14} />
            <span>Memory Viewer</span>
          </button>
          <button
            onClick={() => { setActiveTab("settings"); setIsOpen(true); }}
            className={`flex items-center space-x-2 pb-1 border-b-2 transition-all ${
              activeTab === "settings" && isOpen ? "border-blue-500 text-white font-medium" : "border-transparent text-gray-400 hover:text-white"
            }`}
          >
            <SettingsIcon size={14} />
            <span>Settings</span>
          </button>
        </div>

        <button
          onClick={() => setIsOpen(!isOpen)}
          className="text-gray-400 hover:text-white transition-colors duration-150 p-1"
        >
          {isOpen ? <ChevronDown size={16} /> : <ChevronUp size={16} />}
        </button>
      </div>

      {/* Tabs Drawer Content */}
      {isOpen && (
        <div className="h-64 overflow-y-auto bg-darkBg p-4 border-b border-gray-800">
          
          {/* 1. History Tab Content */}
          {activeTab === "history" && (
            <div className="space-y-3">
              {historyList.length === 0 ? (
                <div className="text-center text-gray-500 py-12">No previous task histories recorded.</div>
              ) : (
                historyList.map((hist) => (
                  <div key={hist.id} className="p-3 bg-cardBg border border-gray-800 rounded-lg flex flex-col space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-white flex items-center space-x-1">
                        <CheckCircle size={14} className="text-green-500 mr-1" />
                        Task #{hist.id}: {hist.prompt}
                      </span>
                      <span className="text-xs text-gray-500">{new Date(hist.timestamp).toLocaleString()}</span>
                    </div>
                    <div className="text-xs text-gray-400">
                      <strong>Modified files:</strong> {hist.files_modified.join(", ") || "None"}
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {/* 2. Logs Tab Content */}
          {activeTab === "logs" && (
            <div className="space-y-2">
              {logsList.length === 0 ? (
                <div className="text-center text-gray-500 py-12">Logs will populate dynamically during execution...</div>
              ) : (
                logsList.map((entry, idx) => (
                  <div key={idx} className="flex items-start space-x-3 text-xs border-b border-gray-800/40 pb-2">
                    <span className="text-gray-500 font-mono shrink-0 select-none">[{entry.timestamp}]</span>
                    <span className={`px-2 py-0.5 border rounded text-[10px] uppercase font-bold shrink-0 ${getAgentColor(entry.agent)}`}>
                      {entry.agent}
                    </span>
                    <span className="text-gray-300 leading-normal">{entry.message}</span>
                  </div>
                ))
              )}
            </div>
          )}

          {/* 3. Memory Tab Content */}
          {activeTab === "memory" && (
            <div className="h-full flex flex-col space-y-2">
              <h4 className="font-semibold text-white flex items-center space-x-2">
                <Database size={14} className="text-teal-400" />
                <span>RAG Memories & Preferences injected in the current task context</span>
              </h4>
              <div className="flex-1 bg-cardBg border border-gray-800 rounded p-3 overflow-y-auto font-mono text-xs text-teal-300 leading-relaxed whitespace-pre-wrap">
                {retrievedMemories || "No memories retrieved yet. Send a prompt to inject RAG contexts."}
              </div>
            </div>
          )}

          {/* 4. Settings Tab Content */}
          {activeTab === "settings" && (
            <form onSubmit={handleSaveSettings} className="grid grid-cols-2 gap-6 max-w-3xl">
              <div className="space-y-4">
                <div className="flex flex-col space-y-1">
                  <label className="text-xs font-semibold text-gray-400 uppercase">Provider / API Key</label>
                  <select
                    value={apiKey === "ollama" ? "ollama" : "openrouter"}
                    onChange={(e) => setApiKey(e.target.value === "ollama" ? "ollama" : "")}
                    className="bg-cardBg border border-gray-800 rounded px-3 py-2 text-white outline-none focus:border-blue-500"
                  >
                    <option value="ollama">Ollama (Local Models)</option>
                    <option value="openrouter">OpenRouter API Key (Cloud)</option>
                  </select>
                </div>

                {apiKey !== "ollama" && (
                  <div className="flex flex-col space-y-1">
                    <label className="text-xs font-semibold text-gray-400 uppercase">OpenRouter Key</label>
                    <input
                      type="password"
                      value={apiKey}
                      onChange={(e) => setApiKey(e.target.value)}
                      placeholder="Paste OpenRouter API Key..."
                      className="bg-cardBg border border-gray-800 rounded px-3 py-2 text-white outline-none focus:border-blue-500"
                    />
                  </div>
                )}

                <div className="flex flex-col space-y-1">
                  <label className="text-xs font-semibold text-gray-400 uppercase">LLM Target Model</label>
                  <input
                    type="text"
                    value={model}
                    onChange={(e) => setModel(e.target.value)}
                    className="bg-cardBg border border-gray-800 rounded px-3 py-2 text-white outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <div className="space-y-4 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between text-xs font-semibold text-gray-400 uppercase mb-1">
                    <span>Model Temperature</span>
                    <span className="text-white">{temp}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="1.0"
                    step="0.1"
                    value={temp}
                    onChange={(e) => setTemp(parseFloat(e.target.value))}
                    className="w-full h-1 bg-gray-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
                  />
                </div>

                <div className="flex flex-col space-y-1">
                  <label className="text-xs font-semibold text-gray-400 uppercase">Workspace Path</label>
                  <input
                    type="text"
                    disabled
                    value={settings?.workspace_path || "Loading..."}
                    className="bg-cardBg/40 border border-gray-800/80 rounded px-3 py-2 text-gray-500 select-all outline-none"
                  />
                </div>

                <div className="flex items-center justify-between">
                  {saveSuccess ? (
                    <span className="text-xs text-green-500 font-medium animate-pulse">Settings saved successfully!</span>
                  ) : (
                    <span />
                  )}
                  <button
                    type="submit"
                    className="bg-blue-600 hover:bg-blue-700 active:scale-[0.98] transition-all text-white font-medium rounded px-4 py-2 flex items-center space-x-1"
                  >
                    <Sliders size={14} />
                    <span>Save Changes</span>
                  </button>
                </div>
              </div>
            </form>
          )}

        </div>
      )}
    </div>
  );
};

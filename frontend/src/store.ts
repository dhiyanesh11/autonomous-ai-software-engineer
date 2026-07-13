import { create } from "zustand";
import axios from "axios";

// API Base URL
export const API_BASE = `http://${window.location.hostname}:8000`;

export interface Task {
  id: number;
  description: string;
  status: "pending" | "in_progress" | "completed" | "failed";
}

export interface ChatMessage {
  sender: "user" | "AI";
  text: string;
}

export interface LogEntry {
  agent: "Planner" | "Executor" | "Debugger" | "Reviewer" | "Memory" | "Manager" | "System";
  message: string;
  type: "info" | "success" | "warning" | "error";
  timestamp: string;
}

export interface Settings {
  OPENROUTER_API_KEY: string;
  MODEL: string;
  MAX_TOKENS: string;
  TEMPERATURE: string;
  workspace_path: string;
}

interface AppState {
  // Workspace Files
  workspaceFiles: any[];
  selectedFilePath: string | null;
  activeFileContent: string | null;
  
  // Real-time Agent State
  activeAgent: string;
  agentStates: Record<string, "idle" | "running" | "completed" | "waiting" | "failed">;
  planTasks: Task[];
  terminalOutput: string[];
  logsList: LogEntry[];
  retrievedMemories: string;
  
  // Chat Conversation
  chatMessages: ChatMessage[];
  isStreaming: boolean;
  
  // History & Settings
  historyList: any[];
  settings: Settings | null;
  
  // Actions
  fetchWorkspaceFiles: () => Promise<void>;
  selectFile: (path: string) => Promise<void>;
  fetchHistory: () => Promise<void>;
  fetchSettings: () => Promise<void>;
  saveSettings: (settings: Partial<Settings>) => Promise<boolean>;
  sendMessage: (message: string) => void;
  resetPipeline: () => void;
  addTerminalLine: (line: string) => void;
  addLogEntry: (agent: LogEntry["agent"], message: string, type?: LogEntry["type"]) => void;
}

export const useStore = create<AppState>((set, get) => ({
  workspaceFiles: [],
  selectedFilePath: null,
  activeFileContent: null,
  
  activeAgent: "Idle",
  agentStates: {
    Planner: "idle",
    Executor: "idle",
    Debugger: "idle",
    Reviewer: "idle",
    Memory: "idle",
    Manager: "idle",
  },
  planTasks: [],
  terminalOutput: ["Terminal ready. Awaiting prompts..."],
  logsList: [],
  retrievedMemories: "",
  
  chatMessages: [
    { sender: "AI", text: "Hello! I am your Autonomous AI Software Engineer. How can I help you build today?" }
  ],
  isStreaming: false,
  
  historyList: [],
  settings: null,

  fetchWorkspaceFiles: async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/workspace/files`);
      set({ workspaceFiles: res.data });
    } catch (e) {
      console.error("Failed to fetch workspace files:", e);
    }
  },

  selectFile: async (path: string) => {
    try {
      const res = await axios.get(`${API_BASE}/api/workspace/file`, { params: { path } });
      set({ selectedFilePath: path, activeFileContent: res.data.content });
    } catch (e) {
      console.error("Failed to read file:", e);
    }
  },

  fetchHistory: async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/history`);
      set({ historyList: res.data });
    } catch (e) {
      console.error("Failed to fetch history:", e);
    }
  },

  fetchSettings: async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/settings`);
      set({ settings: res.data });
    } catch (e) {
      console.error("Failed to fetch settings:", e);
    }
  },

  saveSettings: async (newSettings: Partial<Settings>) => {
    try {
      const payload = { ...get().settings, ...newSettings };
      await axios.post(`${API_BASE}/api/settings`, payload);
      set({ settings: payload as Settings });
      return true;
    } catch (e) {
      console.error("Failed to save settings:", e);
      return false;
    }
  },

  addTerminalLine: (line: string) => {
    const timestamp = new Date().toLocaleTimeString();
    set((state) => ({
      terminalOutput: [...state.terminalOutput, `[${timestamp}] ${line}`]
    }));
  },

  addLogEntry: (agent: LogEntry["agent"], message: string, type: LogEntry["type"] = "info") => {
    const entry: LogEntry = {
      agent,
      message,
      type,
      timestamp: new Date().toLocaleTimeString()
    };
    set((state) => ({
      logsList: [entry, ...state.logsList]
    }));
  },

  resetPipeline: () => {
    set({
      activeAgent: "Idle",
      agentStates: {
        Planner: "idle",
        Executor: "idle",
        Debugger: "idle",
        Reviewer: "idle",
        Memory: "idle",
        Manager: "idle",
      },
      planTasks: [],
      terminalOutput: ["Starting session..."],
      logsList: [],
      retrievedMemories: "",
      isStreaming: true
    });
  },

  sendMessage: (message: string) => {
    get().resetPipeline();
    
    // Add user message to conversation list
    set((state) => ({
      chatMessages: [...state.chatMessages, { sender: "user", text: message }]
    }));
    
    // Connect to WebSocket chat endpoint
    const ws = new WebSocket(`ws://${window.location.hostname}:8000/ws/chat`);
    
    ws.onopen = () => {
      ws.send(JSON.stringify({ message }));
      get().addTerminalLine(`Pipeline started: "${message}"`);
      get().addLogEntry("System", "WebSocket connection initialized", "info");
    };

    ws.onmessage = (event) => {
      const payload = JSON.parse(event.data);
      const { type, data } = payload;
      
      switch (type) {
        case "agent_status":
          const agent = data.agent;
          const status = data.status; // running | completed | waiting
          const msg = data.message;
          
          set((state) => {
            const nextStates = { ...state.agentStates };
            nextStates[agent] = status === "running" ? "running" : status === "completed" ? "completed" : "waiting";
            return {
              activeAgent: agent,
              agentStates: nextStates
            };
          });
          
          get().addLogEntry(agent, msg, status === "completed" ? "success" : "info");
          get().addTerminalLine(`${agent} active: ${msg}`);
          break;
          
        case "plan":
          set({ planTasks: data.tasks });
          get().addLogEntry("Planner", `Generated execution plan checklist containing ${data.tasks.length} tasks`, "success");
          break;
          
        case "task_status":
          set((state) => ({
            planTasks: state.planTasks.map((t) =>
              t.id === data.task_id ? { ...t, status: data.status } : t
            )
          }));
          get().addTerminalLine(`Task ${data.task_id} updated: ${data.status}`);
          break;
          
        case "tool_start":
          get().addTerminalLine(`Executing Tool: ${data.tool} with parameters: ${JSON.stringify(data.arguments)}`);
          get().addLogEntry("Executor", `Invoked tool '${data.tool}'`, "info");
          break;
          
        case "tool_complete":
          get().addTerminalLine(`Tool Result success=${data.result.success || false}`);
          get().addLogEntry("Executor", `Finished tool '${data.tool}'`, "success");
          break;
          
        case "memory_context":
          set({ retrievedMemories: data.context });
          get().addLogEntry("Memory", "Retrieved relevant project memories.", "success");
          break;
          
        case "reviewer_report":
          get().addLogEntry("Reviewer", "Completed quality audit report.", "success");
          break;
          
        case "final_reply":
          set((state) => ({
            chatMessages: [...state.chatMessages, { sender: "AI", text: data.reply }],
            isStreaming: false
          }));
          get().addTerminalLine("Execution plan completed successfully!");
          get().addLogEntry("Manager", "Final response generated.", "success");
          get().fetchWorkspaceFiles(); // Refresh file explorer
          get().fetchHistory(); // Refresh history
          ws.close();
          break;
          
        case "error":
          get().addTerminalLine(`Execution Error: ${data.error}`);
          get().addLogEntry("System", `Execution failed: ${data.error}`, "error");
          set({ isStreaming: false });
          ws.close();
          break;
      }
    };

    ws.onerror = (e) => {
      console.error(e);
      get().addTerminalLine("WebSocket connection encountered an error.");
      set({ isStreaming: false });
    };

    ws.onclose = () => {
      get().addLogEntry("System", "WebSocket connection closed", "info");
    };
  }
}));

import React from "react";
import Editor from "@monaco-editor/react";
import { Code2, ArrowLeftRight } from "lucide-react";
import { useStore } from "../store";

export const CodeViewer: React.FC = () => {
  const selectedFilePath = useStore((state) => state.selectedFilePath);
  const activeFileContent = useStore((state) => state.activeFileContent);

  const getLanguage = (filename: string) => {
    const ext = filename.split(".").pop()?.toLowerCase();
    switch (ext) {
      case "py": return "python";
      case "json": return "json";
      case "md": return "markdown";
      case "js": case "jsx": return "javascript";
      case "ts": case "tsx": return "typescript";
      case "html": return "html";
      case "css": return "css";
      case "sh": case "bash": return "shell";
      default: return "plaintext";
    }
  };

  if (!selectedFilePath || activeFileContent === null) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-editorBg text-gray-500 select-none">
        <Code2 size={48} className="text-gray-700 mb-3 animate-pulse" />
        <p className="text-sm font-medium">Select a file from the workspace explorer to view its code</p>
      </div>
    );
  }

  const language = getLanguage(selectedFilePath);

  return (
    <div className="flex-grow flex flex-col h-full bg-editorBg overflow-hidden">
      {/* File Header Bar */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-800 bg-sidebarBg select-none">
        <div className="flex items-center space-x-2 text-xs font-semibold text-gray-300">
          <ArrowLeftRight size={13} className="text-blue-400" />
          <span>{selectedFilePath}</span>
          <span className="bg-gray-800 text-gray-400 px-1.5 py-0.5 rounded text-[10px] capitalize">
            {language}
          </span>
        </div>
      </div>

      {/* Monaco Code Editor container */}
      <div className="flex-grow w-full h-[calc(100%-33px)]">
        <Editor
          height="100%"
          theme="vs-dark"
          language={language}
          value={activeFileContent}
          options={{
            readOnly: true,
            fontSize: 13,
            fontFamily: "Fira Code, Consolas, Monaco, monospace",
            minimap: { enabled: true },
            lineNumbers: "on",
            wordWrap: "on",
            automaticLayout: true,
            scrollbar: {
              verticalScrollbarSize: 10,
              horizontalScrollbarSize: 10
            }
          }}
        />
      </div>
    </div>
  );
};

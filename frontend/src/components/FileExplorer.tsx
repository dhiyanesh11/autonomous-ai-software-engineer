import React, { useState } from "react";
import { Folder, FolderOpen, FileCode, RefreshCw } from "lucide-react";
import { useStore } from "../store";

interface FileNodeProps {
  node: {
    name: string;
    path: string;
    is_dir: boolean;
    children?: any[];
  };
}

const FileNode: React.FC<FileNodeProps> = ({ node }) => {
  const [isOpen, setIsOpen] = useState(false);
  const selectFile = useStore((state) => state.selectFile);
  const selectedFilePath = useStore((state) => state.selectedFilePath);

  const toggle = () => {
    if (node.is_dir) {
      setIsOpen(!isOpen);
    } else {
      selectFile(node.path);
    }
  };

  const isSelected = selectedFilePath === node.path;

  return (
    <div className="pl-3">
      <button
        onClick={toggle}
        className={`flex items-center space-x-2 py-1 px-2 w-full text-left rounded text-sm transition-colors duration-150 ${
          isSelected ? "bg-blue-600 text-white font-medium" : "text-gray-300 hover:bg-gray-800"
        }`}
      >
        {node.is_dir ? (
          isOpen ? (
            <FolderOpen size={16} className="text-yellow-500 shrink-0" />
          ) : (
            <Folder size={16} className="text-yellow-500 shrink-0" />
          )
        ) : (
          <FileCode size={16} className="text-blue-400 shrink-0" />
        )}
        <span className="truncate">{node.name}</span>
      </button>

      {node.is_dir && isOpen && node.children && (
        <div className="border-l border-gray-800 ml-3">
          {node.children.map((child) => (
            <FileNode key={child.path} node={child} />
          ))}
        </div>
      )}
    </div>
  );
};

export const FileExplorer: React.FC = () => {
  const workspaceFiles = useStore((state) => state.workspaceFiles);
  const fetchWorkspaceFiles = useStore((state) => state.fetchWorkspaceFiles);

  React.useEffect(() => {
    fetchWorkspaceFiles();
  }, [fetchWorkspaceFiles]);

  return (
    <div className="flex flex-col h-full bg-sidebarBg border-r border-gray-800 w-64 select-none">
      <div className="flex items-center justify-between p-3 border-b border-gray-800">
        <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Workspace</h3>
        <button
          onClick={() => fetchWorkspaceFiles()}
          className="text-gray-400 hover:text-white transition-colors duration-150"
          title="Refresh Workspace"
        >
          <RefreshCw size={14} />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto py-2">
        {workspaceFiles.length === 0 ? (
          <div className="text-center text-xs text-gray-500 py-8">Empty Workspace</div>
        ) : (
          workspaceFiles.map((node) => <FileNode key={node.path} node={node} />)
        )}
      </div>
    </div>
  );
};

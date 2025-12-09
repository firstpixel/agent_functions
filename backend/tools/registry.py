import os
import importlib.util
import sys
import json
from typing import Callable, Dict, List, Any

class Tool:
    def __init__(self, name: str, func: Callable, description: str, parameters: Dict):
        self.name = name
        self.func = func
        self.description = description
        self.parameters = parameters

    def execute(self, **kwargs):
        return self.func(**kwargs)

class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register(self, tool: Tool):
        print(f"Registering tool: {tool.name}")
        self.tools[tool.name] = tool

    def get_tool(self, name: str):
        return self.tools.get(name)

    def get_all_tools(self):
        return list(self.tools.values())

    def load_tools_from_folder(self, folder_path: str):
        print(f"Loading tools from {folder_path}")
        # Add the folder to sys.path so imports work if needed
        if folder_path not in sys.path:
            sys.path.append(folder_path)

        for filename in os.listdir(folder_path):
            if filename.endswith(".py") and filename not in ["__init__.py", "registry.py"]:
                module_name = filename[:-3]
                file_path = os.path.join(folder_path, filename)
                
                try:
                    spec = importlib.util.spec_from_file_location(module_name, file_path)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Check for a 'get_tools' function
                        if hasattr(module, "get_tools"):
                            tools = module.get_tools()
                            for tool in tools:
                                self.register(tool)
                except Exception as e:
                    print(f"Error loading module {module_name}: {e}")

registry = ToolRegistry()

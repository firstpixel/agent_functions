import json
import re
import logging
from .llm import LLMClient
from .tools.registry import registry
import backend.tools.core as core_tools

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Agent:
    def __init__(self):
        self.llm = LLMClient()
        self.max_steps = 10
        # Load initial tools
        for tool in core_tools.get_tools():
            registry.register(tool)
        
        # Load any dynamic tools
        # Assuming we are running from root, tools dir is backend/tools
        import os
        tools_dir = os.path.join(os.path.dirname(__file__), "tools")
        registry.load_tools_from_folder(tools_dir)

    def build_system_prompt(self):
        tools_desc = "\n".join([f"{t.name}: {t.description}" for t in registry.tools.values()])
        tool_names = ", ".join(registry.tools.keys())
        
        return f"""Answer the following questions as best you can. You have access to the following tools:

{tools_desc}
If you need a tool that is not available, you should read the files to understand how is the structure of the project and create a tool for it, and use it.
Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!
"""

    def run(self, query: str):
        logger.info(f"Starting agent run with query: {query}")
        history = [
            {"role": "system", "content": self.build_system_prompt()},
            {"role": "user", "content": f"Question: {query}"}
        ]
        
        steps = []

        for i in range(self.max_steps):
            logger.info(f"Step {i+1}/{self.max_steps}")
            # Generate thought/action
            response = self.llm.generate(history, stop=["Observation:"])
            logger.info(f"LLM Response: {response}")
            
            # Parse response
            if "Final Answer:" in response:
                final_answer = response.split("Final Answer:")[-1].strip()
                logger.info(f"Final Answer found: {final_answer}")
                steps.append({"type": "response", "content": response})
                return {"answer": final_answer, "steps": steps}

            # Regex to find action
            # We look for the LAST Action: in the response to avoid parsing previous examples if the model hallucinates history
            # But usually the model outputs one step at a time.
            
            action_match = re.search(r"Action:\s*(.*?)\n", response)
            action_input_match = re.search(r"Action Input:\s*(.*)", response, re.DOTALL)
            
            if action_match and action_input_match:
                action = action_match.group(1).strip()
                action_input = action_input_match.group(1).strip()
                
                # Cleanup input
                if "Observation:" in action_input:
                    action_input = action_input.split("Observation:")[0].strip()

                logger.info(f"Action: {action}")
                logger.info(f"Action Input: {action_input}")

                steps.append({"type": "thought", "content": response})
                
                tool = registry.get_tool(action)
                if tool:
                    try:
                        tool_args = {}
                        # Try JSON first
                        try:
                            tool_args = json.loads(action_input)
                        except:
                            # Heuristic: if tool has 1 arg, use the whole input
                            props = tool.parameters.get("properties", {})
                            if len(props) == 1:
                                key = list(props.keys())[0]
                                tool_args = {key: action_input}
                            else:
                                # If multiple args and not JSON, we can't easily guess. 
                                # Maybe it's a string representation?
                                pass
                        
                        if not isinstance(tool_args, dict):
                             # If json.loads returned a list or something else
                             tool_args = {}

                        observation = tool.execute(**tool_args)
                        logger.info(f"Observation: {observation}")
                    except Exception as e:
                        observation = f"Error executing tool: {e}"
                        logger.error(f"Tool execution error: {e}")
                else:
                    observation = f"Tool {action} not found."
                    logger.warning(f"Tool {action} not found")
                
                steps.append({"type": "observation", "content": str(observation)})
                
                history.append({"role": "assistant", "content": response})
                history.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                logger.info("No action found in response, waiting for continuation or final answer.")
                steps.append({"type": "thought", "content": response})
                history.append({"role": "assistant", "content": response})
                if "Final Answer" not in response:
                     history.append({"role": "user", "content": "Please continue. If you have the answer, say Final Answer: ..."})

        logger.warning("Agent timed out")
        return {"answer": "Agent timed out", "steps": steps}

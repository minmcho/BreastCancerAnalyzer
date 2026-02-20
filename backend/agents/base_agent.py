import os
import json
from typing import AsyncGenerator, List, Dict, Any, Callable
import anthropic
from dotenv import load_dotenv

load_dotenv()


class BaseAgent:
    """
    Base class for all healthcare AI agents.
    Implements a manual agentic loop with SSE streaming over the Anthropic SDK.
    """

    MODEL = "claude-opus-4-6"
    MAX_TOKENS = 16000

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.system_prompt: str = ""
        self.tool_definitions: List[Dict[str, Any]] = []

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Any:
        """
        Override in subclasses to dispatch tool calls to the correct handler.
        Returns a JSON-serialisable result.
        """
        raise NotImplementedError(f"Tool '{tool_name}' not implemented in {self.__class__.__name__}")

    async def stream_analysis(
        self,
        query: str,
        context: Dict[str, Any] | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Run a manual agentic loop and yield SSE-formatted strings.

        Yielded event shapes:
          {"type": "text",     "content": "<chunk>"}
          {"type": "thinking", "content": "<thinking chunk>"}
          {"type": "tool_use", "name": "<tool>", "input": {...}}
          {"type": "tool_result", "name": "<tool>", "result": {...}}
          {"type": "error",    "content": "<message>"}
          {"type": "done"}
        """
        # Build the initial user message
        user_content = query
        if context:
            context_str = json.dumps(context, indent=2)
            user_content = f"{query}\n\nContext:\n{context_str}"

        current_messages: List[Dict[str, Any]] = [
            {"role": "user", "content": user_content}
        ]

        try:
            while True:
                # ----------------------------------------------------------------
                # Call the Anthropic API with streaming
                # ----------------------------------------------------------------
                tool_calls_detected: bool = False
                final_message = None

                with self.client.messages.stream(
                    model=self.MODEL,
                    max_tokens=self.MAX_TOKENS,
                    system=self.system_prompt,
                    tools=self.tool_definitions if self.tool_definitions else anthropic.NOT_GIVEN,
                    messages=current_messages,
                ) as stream:
                    # Stream text/thinking deltas as they arrive
                    for event in stream:
                        event_type = getattr(event, "type", None)

                        if event_type == "content_block_delta":
                            delta = getattr(event, "delta", None)
                            if delta is None:
                                continue
                            delta_type = getattr(delta, "type", None)

                            if delta_type == "text_delta":
                                text = getattr(delta, "text", "")
                                if text:
                                    yield f'data: {json.dumps({"type": "text", "content": text})}\n\n'

                            elif delta_type == "thinking_delta":
                                thinking = getattr(delta, "thinking", "")
                                if thinking:
                                    yield f'data: {json.dumps({"type": "thinking", "content": thinking})}\n\n'

                        elif event_type == "message_delta":
                            delta = getattr(event, "delta", None)
                            if delta and getattr(delta, "stop_reason", None) == "tool_use":
                                tool_calls_detected = True

                    # Collect the full final message after the stream closes
                    final_message = stream.get_final_message()

                if final_message is None:
                    yield f'data: {json.dumps({"type": "error", "content": "No response received from model"})}\n\n'
                    yield f'data: {json.dumps({"type": "done"})}\n\n'
                    break

                stop_reason = final_message.stop_reason

                # ----------------------------------------------------------------
                # If the model finished without tool calls → we are done
                # ----------------------------------------------------------------
                if stop_reason == "end_turn" or not tool_calls_detected:
                    yield f'data: {json.dumps({"type": "done"})}\n\n'
                    break

                # ----------------------------------------------------------------
                # Process tool calls in the agentic loop
                # ----------------------------------------------------------------
                # Append the assistant turn (may contain text + tool_use blocks)
                current_messages.append(
                    {"role": "assistant", "content": final_message.content}
                )

                tool_results = []
                for block in final_message.content:
                    block_type = getattr(block, "type", None)
                    if block_type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input or {}
                        tool_use_id = block.id

                        # Notify the client which tool is being called
                        yield f'data: {json.dumps({"type": "tool_use", "name": tool_name, "input": tool_input})}\n\n'

                        # Execute the tool
                        try:
                            result = self._execute_tool(tool_name, tool_input)
                        except Exception as exc:
                            result = {"error": str(exc)}

                        # Notify the client of the tool result
                        yield f'data: {json.dumps({"type": "tool_result", "name": tool_name, "result": result})}\n\n'

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": json.dumps(result),
                        })

                # Feed tool results back as a user message and continue the loop
                if tool_results:
                    current_messages.append({"role": "user", "content": tool_results})
                else:
                    # No tool results collected despite tool_use stop — exit
                    yield f'data: {json.dumps({"type": "done"})}\n\n'
                    break

        except anthropic.APIConnectionError as exc:
            yield f'data: {json.dumps({"type": "error", "content": f"API connection error: {str(exc)}"})}\n\n'
            yield f'data: {json.dumps({"type": "done"})}\n\n'
        except anthropic.RateLimitError as exc:
            yield f'data: {json.dumps({"type": "error", "content": f"Rate limit exceeded: {str(exc)}"})}\n\n'
            yield f'data: {json.dumps({"type": "done"})}\n\n'
        except anthropic.APIStatusError as exc:
            yield f'data: {json.dumps({"type": "error", "content": f"API error {exc.status_code}: {exc.message}"})}\n\n'
            yield f'data: {json.dumps({"type": "done"})}\n\n'
        except Exception as exc:
            yield f'data: {json.dumps({"type": "error", "content": f"Unexpected error: {str(exc)}"})}\n\n'
            yield f'data: {json.dumps({"type": "done"})}\n\n'
